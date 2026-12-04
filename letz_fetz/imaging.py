"""Bilder laden, für ein Zielformat vorbereiten und Encoder-Leitern bauen.

Eine "Leiter" ist eine nach Bildqualität absteigend sortierte Liste von
Kodierungen (Sprossen). Die Suche in compressor.py wählt daraus die beste
Sprosse für Zielgröße und Qualitätsschutz.
"""
from __future__ import annotations

import io
import os
import struct
from dataclasses import dataclass, field
from typing import Callable

from PIL import Image, ImageCms, ImageOps

from . import config as C

Image.MAX_IMAGE_PIXELS = C.MAX_IMAGE_PIXELS

_TARGET_CODEC = {"png": "PNG", "webp": "WEBP", "jpeg": "JPEG", "jpg": "JPEG", "ico": "ICO"}
_ORIENTATION = 0x0112
_ALPHA_MODES = ("RGBA", "LA", "PA", "RGBa", "La")
_HIGH_DEPTH = ("I;16", "I;16B", "I;16L", "I;16N", "I", "F")


def codec_for_target(fmt: str) -> str:
    return _TARGET_CODEC[fmt.lower()]


# --- Quelle ------------------------------------------------------------------

@dataclass
class Source:
    path: str
    image: Image.Image          # erstes Bild, ggf. erst bei prepare() dekodiert
    codec: str                  # Pillow-Format: JPEG, PNG, WEBP, BMP, TIFF, GIF
    file_size: int
    animated: bool
    lossless: bool              # Quelle verlustfrei kodiert
    jpeg_quality: int | None
    icc: bytes | None
    exif: Image.Exif | None
    dpi: tuple | None

    @property
    def pixels(self) -> int:
        return self.image.width * self.image.height


def _webp_is_lossless(path: str) -> bool:
    """Liest die RIFF-Chunks: 'VP8L' = verlustfrei, 'VP8 ' = verlustbehaftet."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(12)
            if len(head) < 12 or head[:4] != b"RIFF" or head[8:12] != b"WEBP":
                return False
            while True:
                hdr = fh.read(8)
                if len(hdr) < 8:
                    return False
                tag, size = hdr[:4], struct.unpack("<I", hdr[4:])[0]
                if tag == b"VP8L":
                    return True
                if tag == b"VP8 ":
                    return False
                fh.seek(size + (size & 1), os.SEEK_CUR)
    except OSError:
        return False


def load_source(path: str, *, load_pixels: bool = True) -> Source:
    im = Image.open(path)
    codec = (im.format or "").upper()
    animated = bool(getattr(im, "is_animated", False)) and getattr(im, "n_frames", 1) > 1
    jpeg_q = None
    if codec == "JPEG":
        from .quality import estimate_jpeg_quality
        jpeg_q = estimate_jpeg_quality(im)
        lossless = False
    elif codec == "WEBP":
        lossless = _webp_is_lossless(path)
    elif codec == "TIFF":
        lossless = str(im.info.get("compression", "")).lower() not in ("jpeg", "tiff_jpeg")
    else:
        lossless = True
    if load_pixels:
        im.load()
    exif = im.getexif()
    return Source(
        path=path, image=im, codec=codec, file_size=os.path.getsize(path),
        animated=animated, lossless=lossless, jpeg_quality=jpeg_q,
        icc=im.info.get("icc_profile") or None,
        exif=exif if len(exif) else None,
        dpi=im.info.get("dpi"),
    )


# --- Vorbereitung ------------------------------------------------------------

@dataclass
class Prepared:
    image: Image.Image
    icc: bytes | None
    exif: Image.Exif | None
    dpi: tuple | None
    keep_ok: bool = False       # JPEG "quality=keep" möglich (unverändertes JPEG-Original)
    meta: dict = field(default_factory=dict)


def _to_8bit(im: Image.Image) -> Image.Image:
    """16/32-Bit-Graustufen korrekt auf 8 Bit skalieren (Pillow würde nur abschneiden)."""
    import numpy as np
    a = np.asarray(im)
    if im.mode == "F":
        a8 = np.clip(a, 0, 255)
    else:
        a8 = np.clip(a.astype(np.int64), 0, 65535) >> 8
    return Image.fromarray(a8.astype(np.uint8), "L")


def _has_alpha(im: Image.Image) -> bool:
    return im.mode in _ALPHA_MODES or (im.mode == "P" and "transparency" in im.info)


def _flatten_white(im: Image.Image) -> Image.Image:
    """Transparenz auf Weiß setzen (JPEG kennt keinen Alphakanal)."""
    gray = im.mode in ("LA", "La")
    rgba = im.convert("RGBA")
    bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    out = Image.alpha_composite(bg, rgba).convert("RGB")
    return out.convert("L") if gray else out


def _cmyk_to_rgb(im: Image.Image, icc: bytes | None) -> tuple[Image.Image, bytes | None]:
    """CMYK farbmetrisch korrekt nach sRGB (über das eingebettete ICC-Profil)."""
    if icc:
        try:
            srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
            src_prof = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            out = ImageCms.profileToProfile(im, src_prof, srgb, outputMode="RGB")
            return out, srgb.tobytes()
        except (ImageCms.PyCMSError, OSError, ValueError):
            pass
    return im.convert("RGB"), None


def prepare(src: Source, codec: str, transpose: bool) -> Prepared:
    """Bringt das Quellbild in einen Modus, den das Zielformat verlustfrei aufnimmt.

    transpose=True richtet das Bild nach der EXIF-Ausrichtung aus und entfernt
    das Ausrichtungs-Tag (nötig beim Formatwechsel, da nicht jeder Betrachter
    EXIF-Ausrichtung in PNG/WebP auswertet).
    """
    src.image.load()  # bei einer reinen Kopie entfällt diese Dekodierung vollständig
    im, icc, exif = src.image, src.icc, src.exif
    if transpose and exif is not None and exif.get(_ORIENTATION, 1) not in (1, None):
        im = ImageOps.exif_transpose(im)
        exif = im.getexif()
        exif = exif if len(exif) else None

    mode = im.mode
    if mode in _HIGH_DEPTH and codec != "PNG":
        im = _to_8bit(im)
    elif mode == "F":
        im = _to_8bit(im)
    if im.mode == "CMYK" and codec != "JPEG":
        im, icc = _cmyk_to_rgb(im, icc)

    if codec == "JPEG":
        if _has_alpha(im):
            im = _flatten_white(im)
        elif im.mode == "1":
            im = im.convert("L")
        elif im.mode not in ("L", "RGB", "CMYK"):
            im = im.convert("RGB")
    elif codec == "WEBP":
        if _has_alpha(im):
            im = im.convert("RGBA")
            if im.getextrema()[3][0] == 255:
                im = im.convert("RGB")
        elif im.mode != "RGB":
            im = im.convert("RGB")
    else:  # PNG: alle PNG-Modi (inkl. Palette, 16-Bit-Grau) bleiben verlustfrei erhalten
        if im.mode not in ("1", "L", "LA", "P", "RGB", "RGBA", "I;16", "I"):
            im = im.convert("RGBA" if _has_alpha(im) else "RGB")

    keep_ok = codec == "JPEG" and src.codec == "JPEG" and im is src.image
    return Prepared(image=im, icc=icc, exif=exif, dpi=src.dpi, keep_ok=keep_ok)


# --- Encoder -----------------------------------------------------------------

def encode_ico(src: Source, target_bytes: int | None = None) -> bytes:
    """Windows-ICO mit sieben quadratischen RGBA-Bildern, ohne Verzerrung."""
    if src.codec != "PNG" or min(src.image.size) < C.ICO_MIN_SIZE:
        raise ValueError(C.ICO_SOURCE_HINT)
    im = src.image
    if src.exif and src.exif.get(_ORIENTATION, 1) != 1:
        im = ImageOps.exif_transpose(im)
    rgba = im if im.mode == "RGBA" else im.convert("RGBA")
    if rgba.getchannel("A").getextrema()[0] == 255:
        raise ValueError(C.ICO_SOURCE_HINT + " Die Quelle ist vollständig deckend.")

    # Einmal aus der großen Quelle skalieren; weitere Größen entstehen aus
    # dem 256-px-Master. Kein Vollbild-SSIM, keine Farbquantisierung.
    # Proportionaler Inhalt und transparente Ränder auch bei Rechteckbildern.
    w, h = rgba.size
    size = (max(1, round(256 * w / max(w, h))), max(1, round(256 * h / max(w, h))))
    # RGBA-Resampling in Pillow berücksichtigt den Alphakanal.
    scaled = rgba.resize(size, Image.Resampling.LANCZOS)
    master = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    master.paste(scaled, ((256 - scaled.width) // 2, (256 - scaled.height) // 2))
    frames = [master.resize(size, Image.Resampling.LANCZOS) for size in C.ICO_SIZES[:-1]]
    if any(frame.getchannel("A").getextrema()[0] == 255 for frame in [master, *frames]):
        raise ValueError("ICO: Die Transparenz verschwindet bei mindestens einer Icon-Größe. "
                         "Bitte eine PNG mit ausreichend transparentem Hintergrund verwenden.")
    data = _save(master, "ICO", own_copy=False, sizes=C.ICO_SIZES, append_images=frames)
    if target_bytes is None or len(data) <= target_bytes:
        return data

    # Nur bei verfehltem Kombi-Ziel: stärkere verlustfreie PNG-Kompression.
    # ICO-Verzeichniseinträge enthalten Größe und Offset jedes PNG-Datenblocks.
    # Pillow bietet diese PNG-Encoderoption beim ICO-Speichern nicht direkt an.
    icons = [*frames, master]
    header = bytearray(struct.pack("<HHH", 0, 1, len(icons)))
    payload = bytearray()
    offset = 6 + 16 * len(icons)
    for frame in icons:
        png = _save(frame, "PNG", own_copy=False, optimize=True)
        size = frame.width % 256  # 0 kodiert 256 Pixel im ICO-Format
        header.extend(struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(png), offset))
        payload.extend(png)
        offset += len(png)
    if len(header) + len(payload) < len(data):
        return bytes(header + payload)
    return data


def _meta(p: Prepared, codec: str) -> dict:
    out: dict = {}
    if p.icc:
        out["icc_profile"] = p.icc
    if p.exif is not None:
        out["exif"] = p.exif
    if p.dpi and codec in ("JPEG", "PNG"):
        out["dpi"] = tuple(round(float(v)) for v in p.dpi)
    return out


def _save(im: Image.Image, fmt: str, own_copy: bool = True, **params) -> bytes:
    """Kodiert in den Speicher.

    Pillow legt die Encoder-Parameter am Bildobjekt ab (im.encoderinfo); laufen
    mehrere Kodierungen parallel, braucht daher jede ihr eigenes Bildobjekt.
    """
    buf = io.BytesIO()
    (im.copy() if own_copy else im).save(buf, fmt, **params)
    return buf.getvalue()


def encode_jpeg(p: Prepared, quality: int | str, *, fast: bool = False) -> bytes:
    # Reine Konvertierung braucht keine zweifache Huffman-Optimierung:
    # die Quantisierung/Pixelqualität ist in beiden Varianten identisch.
    params = dict(optimize=not fast, progressive=not fast, **_meta(p, "JPEG"))
    if quality == "keep":
        # benötigt das Original-JPEG-Objekt (Quantisierungstabellen); nur diese
        # Sprosse nutzt es direkt, alle anderen arbeiten auf Kopien
        params["quality"] = "keep"
        params["subsampling"] = "keep"
        return _save(p.image, "JPEG", own_copy=False, **params)
    params["quality"] = int(quality)
    if p.image.mode != "L":
        params["subsampling"] = 0 if quality >= C.JPEG_Q_444 else 2
    try:
        return _save(p.image, "JPEG", own_copy=not fast, **params)
    except OSError as exc:
        # Bei sehr großen/rauschreichen Bildern kann libjpeg mit optimiertem,
        # progressivem JPEG am Ausgabepuffer scheitern. Nur diesen Fehler
        # abfangen: gleiche Quantisierung, kompatible sequenzielle Kodierung.
        if fast or "broken data stream when writing image file" not in str(exc):
            raise
        params["optimize"] = False
        params["progressive"] = False
        return _save(p.image, "JPEG", **params)


def encode_webp(p: Prepared, quality: int | None, lossless: bool = False,
                image: Image.Image | None = None, *, own_copy: bool = True) -> bytes:
    params = dict(method=C.WEBP_METHOD, **_meta(p, "WEBP"))
    if lossless:
        params.update(lossless=True, quality=C.WEBP_LOSSLESS_EFFORT)
    else:
        params.update(quality=int(quality), alpha_quality=100)
    return _save(image or p.image, "WEBP", own_copy=own_copy, **params)


def encode_png(p: Prepared, image: Image.Image, *, own_copy: bool = True) -> bytes:
    level = C.PNG_LEVEL_TRUECOLOR if image.mode in ("RGB", "RGBA", "I;16", "I") else C.PNG_LEVEL_PALETTE
    return _save(image, "PNG", own_copy=own_copy, compress_level=level, **_meta(p, "PNG"))


def png_reduce(im: Image.Image) -> tuple[Image.Image, int]:
    """Verlustfreie Modus-Reduktion für PNG.

    * Alphakanal ohne Transparenz entfernen
    * Graustufen erkennen (R = G = B)
    * <= 256 Farben -> exakte Palette (Zuordnung per binärer Suche, verlustfrei)
    Rückgabe: (reduziertes Bild, Anzahl Farben oder 257 für "mehr als 256").
    """
    import numpy as np
    if im.mode in ("RGBA", "LA") and im.getextrema()[-1][0] == 255:
        im = im.convert("RGB" if im.mode == "RGBA" else "L")
    if im.mode == "RGB":
        a = np.asarray(im)
        if np.array_equal(a[..., 0], a[..., 1]) and np.array_equal(a[..., 1], a[..., 2]):
            im = Image.fromarray(np.ascontiguousarray(a[..., 0]), "L")
    if im.mode in ("1", "P", "I;16", "I"):
        colors = im.getcolors(256)
        return im, len(colors) if colors else 257
    colors = im.getcolors(256)
    if colors is None:
        return im, 257
    if im.mode in ("RGB", "RGBA"):
        a = np.asarray(im).astype(np.uint32)
        chans = a.shape[2]
        packed = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
        if chans == 4:
            packed |= a[..., 3] << 24
        keys = np.sort(np.array(
            [(c[3] << 24 if chans == 4 else 0) | (c[0] << 16) | (c[1] << 8) | c[2] for _, c in colors],
            dtype=np.uint32))
        idx = np.searchsorted(keys, packed).astype(np.uint8)
        pal_img = Image.fromarray(idx, "P")
        palette = []
        alphas = []
        for k in keys.tolist():
            palette += [(k >> 16) & 255, (k >> 8) & 255, k & 255]
            alphas.append((k >> 24) & 255)
        pal_img.putpalette(palette)
        if chans == 4 and min(alphas) < 255:
            pal_img.info["transparency"] = bytes(alphas)
        return pal_img, len(colors)
    return im, len(colors)                       # L / LA mit <= 256 Werten bleibt


def quantize(im: Image.Image, colors: int) -> Image.Image:
    """Verlustbehaftete Palette (Median-Cut bzw. Octree) mit Floyd-Steinberg-Fehlerdiffusion."""
    if _has_alpha(im):
        base = im.convert("RGBA")
        method = Image.Quantize.FASTOCTREE
    else:
        base = im if im.mode == "RGB" else im.convert("RGB")
        method = Image.Quantize.MEDIANCUT
    return base.quantize(colors=colors, method=method, dither=Image.Dither.FLOYDSTEINBERG)


# --- Leitern -----------------------------------------------------------------

@dataclass
class Rung:
    label: str
    encode: Callable[[], bytes]
    lossless: bool = False


def jpeg_ladder(p: Prepared, src: Source) -> list[Rung]:
    rungs: list[Rung] = []
    # verlustfreie Quelle: Leiter bis Q100, damit kleine Ziele (z. B. 20 %) mit
    # maximal möglicher Qualität erreicht werden; verlustbehaftete Quelle: bis Q95
    top = 100 if src.lossless else C.JPEG_Q_MAX
    if p.keep_ok:
        rungs.append(Rung("JPEG Originaltabellen", lambda: encode_jpeg(p, "keep")))
        if src.jpeg_quality:
            top = min(top, src.jpeg_quality)       # höhere Stufen bringen keine Qualität zurück
    low = min(C.JPEG_Q_MIN, top)
    rungs += [Rung(f"JPEG Q{q}", (lambda q=q: encode_jpeg(p, q))) for q in range(top, low - 1, -1)]
    return rungs


def webp_ladder(p: Prepared, src: Source) -> list[Rung]:
    rungs: list[Rung] = []
    if src.lossless:
        rungs.append(Rung("WEBP verlustfrei", lambda: encode_webp(p, None, lossless=True), lossless=True))
    top = 100 if src.lossless else C.WEBP_Q_MAX
    rungs += [Rung(f"WEBP Q{q}", (lambda q=q: encode_webp(p, q)))
              for q in range(top, C.WEBP_Q_MIN - 1, -1)]
    return rungs


def png_ladder(p: Prepared, lossy: bool = True) -> list[Rung]:
    reduced, ncolors = png_reduce(p.image)
    rungs = [Rung("PNG verlustfrei", lambda: encode_png(p, reduced), lossless=True)]
    if lossy and reduced.mode not in ("1", "I;16", "I"):
        for c in C.PNG_PALETTE_STEPS:
            if c < ncolors:
                rungs.append(Rung(f"PNG {c} Farben", (lambda c=c: encode_png(p, quantize(reduced, c)))))
    return rungs


def ladder_for(codec: str, p: Prepared, src: Source) -> list[Rung]:
    if codec == "JPEG":
        return jpeg_ladder(p, src)
    if codec == "WEBP":
        return webp_ladder(p, src)
    return png_ladder(p)


def convert_rung(codec: str, p: Prepared, src: Source) -> Rung:
    """Reine Konvertierung: höchste Bildtreue im Zielformat."""
    if codec == "JPEG":
        return Rung(f"JPEG Q{C.CONVERT_JPEG_Q}", lambda: encode_jpeg(p, C.CONVERT_JPEG_Q, fast=True))
    if codec == "WEBP":
        if src.lossless:
            return Rung("WEBP verlustfrei", lambda: encode_webp(p, None, lossless=True, own_copy=False), lossless=True)
        return Rung(f"WEBP Q{C.CONVERT_WEBP_Q}", lambda: encode_webp(p, C.CONVERT_WEBP_Q, own_copy=False))
    reduced, _ = png_reduce(p.image)
    return Rung("PNG verlustfrei", lambda: encode_png(p, reduced, own_copy=False), lossless=True)


# --- Thumbnails --------------------------------------------------------------

def make_thumbnail(path: str, size: int) -> dict:
    """Kleines RGBA-Vorschaubild. JPEG wird per DCT-Skalierung (draft) bereits
    beim Dekodieren verkleinert -> bis zu 8x schneller."""
    with Image.open(path) as im:
        w, h = im.size
        fmt = (im.format or "").upper()
        if fmt == "JPEG":
            im.draft("RGB", (size * 2, size * 2))
        exif = im.getexif()
        if im.mode in _HIGH_DEPTH:
            im = _to_8bit(im)
        elif im.mode not in ("L", "RGB", "RGBA", "LA", "CMYK"):
            im = im.convert("RGBA")                 # Palette/1-Bit: sonst nur Nearest-Skalierung
        im.thumbnail((size, size), Image.Resampling.LANCZOS, reducing_gap=2.0)
        rgba = im.convert("RGBA")
        method = {2: Image.Transpose.FLIP_LEFT_RIGHT, 3: Image.Transpose.ROTATE_180,
                  4: Image.Transpose.FLIP_TOP_BOTTOM, 5: Image.Transpose.TRANSPOSE,
                  6: Image.Transpose.ROTATE_270, 7: Image.Transpose.TRANSVERSE,
                  8: Image.Transpose.ROTATE_90}.get(exif.get(_ORIENTATION, 1))
        if method is not None:
            rgba = rgba.transpose(method)
    return {"w": rgba.width, "h": rgba.height, "rgba": rgba.tobytes(),
            "width": w, "height": h, "format": fmt, "bytes": os.path.getsize(path)}
