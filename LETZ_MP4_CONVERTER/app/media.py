import json
import os
import shutil
import stat
import subprocess
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

NAMES = ('ffmpeg', 'ffprobe', 'ffplay')
SUFFIX = '.exe' if os.name == 'nt' else ''
def available_cpu():
    counter = getattr(os, 'process_cpu_count', None)
    count = counter() if counter else None
    if not count:
        try:
            count = len(os.sched_getaffinity(0))
        except (AttributeError, OSError):
            count = os.cpu_count()
    return max(1, count or 1)


CPU = available_cpu()
BUDGET = max(1, CPU - 1)
FLAGS = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


class MediaProcessError(RuntimeError):
    pass


def run(args, timeout=60, cwd=None):
    p = subprocess.run([str(x) for x in args], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=timeout, creationflags=FLAGS, cwd=cwd)
    if p.returncode:
        raise MediaProcessError(p.stderr.decode('utf-8', 'replace').strip()[-1800:] or f'Exit {p.returncode}')
    return p.stdout


class Tools:
    def __init__(self, directory):
        self.directory = Path(directory).resolve()

    def exe(self, name):
        return self.directory / (name + SUFFIX)

    def validate(self):
        def check(name):
            exe = self.exe(name)
            if not exe.is_file():
                raise RuntimeError(f'{name}{SUFFIX} fehlt.')
            if name == 'ffmpeg':
                # Listing encoders already verifies the executable; no extra process.
                enc = run([exe, '-hide_banner', '-encoders'], 20)
                if b'libmp3lame' not in enc:
                    raise RuntimeError('FFmpeg enthält keinen libmp3lame-Encoder.')
            else:
                run([exe, '-version'], 15)
        with ThreadPoolExecutor(max_workers=min(BUDGET, len(NAMES))) as pool:
            list(pool.map(check, NAMES))
        return self


def import_tools(source, target):
    source, target = Path(source).resolve(), Path(target).resolve()
    if source == target:
        return Tools(target).validate()
    for name in NAMES:
        if not (source / (name + SUFFIX)).is_file():
            raise RuntimeError(f'{name}{SUFFIX} fehlt im ausgewählten Ordner.')
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.import-', dir=target.parent) as temp:
        stage = Path(temp) / 'bin'
        stage.mkdir()
        files = [source / (name + SUFFIX) for name in NAMES]
        if os.name == 'nt':
            files += [p for p in source.iterdir() if p.is_file() and p.suffix.lower() == '.dll']
        with ThreadPoolExecutor(max_workers=BUDGET) as pool:
            list(pool.map(lambda p: shutil.copy2(p, stage / p.name), files))
        Tools(stage).validate()
        backup = Path(temp) / 'previous'
        if target.exists():
            target.rename(backup)
        try:
            stage.rename(target)
        except BaseException:
            if backup.exists():
                backup.rename(target)
            raise
    return Tools(target)


def check_source(path):
    try:
        with path.open('rb') as source:
            source.read(1)
    except FileNotFoundError as e:
        raise RuntimeError(f'Quelldatei nicht gefunden: {path}. Datei erneut am Originalort bereitstellen.') from e
    except PermissionError as e:
        raise RuntimeError(f'Kein Lesezugriff auf Quelldatei: {path}. Dateisperre oder Windows-Berechtigungen prüfen.') from e
    except OSError as e:
        raise RuntimeError(f'Quelldatei nicht lesbar: {path}: {e}') from e


def path_error(error):
    message = str(error).lower()
    return any(t in message for t in ('no such file', 'permission denied', 'access is denied',
               'access denied', 'filename too long', 'file name too long',
               'protocol not found', 'cannot find the file', 'sharing violation',
               'the system cannot find', 'invalid filename')) or (
                   'invalid argument' in message and 'opening input' in message)


@contextmanager
def source_alias(path, preferred, allow_temp=True):
    # Only on FFmpeg path errors. Relative ASCII names bypass old Windows builds'
    # filename encoding/length limitations. Prefer a hard link, never move the source.
    try:
        stage = tempfile.TemporaryDirectory(prefix='.letz-input-', dir=preferred)
    except OSError:
        if not allow_temp:
            raise
        stage = tempfile.TemporaryDirectory(prefix='letz-input-')
    with stage as directory:
        root = Path(directory).resolve()
        alias = root / ('input.mp3' if path.suffix.lower() == '.mp3' else 'input.mp4')
        try:
            # Avoid a read-only Windows hard link: deleting it can require changing shared attributes.
            if os.name == 'nt' and getattr(path.stat(), 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_READONLY:
                shutil.copyfile(path, alias)
            else:
                os.link(path, alias)
        except OSError:
            shutil.copyfile(path, alias)
        yield alias, root


def with_source(path, preferred, operation, allow_temp=True, on_retry=None):
    path = Path(path).absolute()
    check_source(path)
    try:
        return operation(path, None)
    except MediaProcessError as original:
        if not path_error(original):
            raise
        check_source(path)
        if on_retry:
            on_retry()
        try:
            with source_alias(path, preferred, allow_temp) as (alias, root):
                return operation(alias, root)
        except (OSError, RuntimeError) as fallback:
            raise RuntimeError(f'FFmpeg-Dateizugriff fehlgeschlagen: {path}\nDirekt: {original}\nAlternativer Zugriff: {fallback}') from fallback


def probe(tools, path, cwd=None):
    raw = run([tools.exe('ffprobe'), '-v', 'error', '-threads', '1',
               '-show_entries', 'stream=index,codec_type,codec_name,duration,width,height:stream_disposition=attached_pic:format=duration:format_tags', '-of', 'json', path], cwd=cwd)
    return json.loads(raw)


def positive_duration(*values):
    for v in values:
        try:
            n = float(v)
            if 0 < n < float('inf'):
                return n
        except (ValueError, TypeError):
            pass
    return 0.0


def inspect(tools, path):
    path = Path(path).absolute()
    return with_source(path, path.parent, lambda source, cwd: _inspect(tools, source.name if cwd else source, path.stem, cwd))


def _inspect(tools, path, stem, cwd):
    data = probe(tools, path, cwd=cwd)
    streams = data.get('streams', [])
    audio = next((s for s in streams if s.get('codec_type') == 'audio'), None)
    if audio is None:
        raise RuntimeError('Keine Audiospur vorhanden.')
    cover = next((s for s in streams if s.get('codec_type') == 'video' and s.get('disposition', {}).get('attached_pic') == 1), None)
    fmt = data.get('format', {})
    tags = {k.lower(): v for k, v in fmt.get('tags', {}).items()}
    title = str(tags.get('title') or stem)
    duration = positive_duration(audio.get('duration'), fmt.get('duration'))
    if not duration:
        raise RuntimeError('Audiodauer konnte nicht ermittelt werden.')
    preview = extract_preview(tools, path, cover, cwd=cwd) if cover else None
    return {'title': title, 'duration': duration, 'audio': audio['index'],
            'cover_index': cover['index'] if cover else None,
            'cover_codec': cover.get('codec_name') if cover else None, 'preview': preview}


def image_mime(data):
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'image/png'
    if data.startswith(b'\xff\xd8'):
        return 'image/jpeg'
    raise RuntimeError('Cover besitzt kein unterstütztes Bildformat.')


def extract_cover(tools, path, cover, cwd=None):
    # JPEG/PNG packets are copied byte-for-byte, other formats are converted once.
    codec = 'copy' if cover.get('codec_name') in ('mjpeg', 'png') else 'mjpeg'
    data = run([tools.exe('ffmpeg'), '-v', 'error', '-nostdin', '-threads', '1',
                '-i', path, '-map', f"0:{cover['index']}", '-frames:v', '1',
                '-filter_threads', '1', '-c:v', codec, '-threads:v', '1',
                '-f', 'image2pipe', 'pipe:1'], cwd=cwd)
    image_mime(data)
    return data


def small_cover(cover):
    return (cover.get('codec_name') in ('mjpeg', 'png') and
            0 < (cover.get('width') or 0) <= 512 and
            0 < (cover.get('height') or 0) <= 512)


def extract_preview(tools, path, cover, cwd=None):
    if small_cover(cover):
        data = extract_cover(tools, path, cover, cwd=cwd)
        if len(data) <= 512 * 1024:
            return data
    preview = run([tools.exe('ffmpeg'), '-v', 'error', '-nostdin', '-threads', '1',
                   '-i', path, '-map', f"0:{cover['index']}", '-frames:v', '1',
                   '-filter_threads', '1', '-vf', 'scale=512:512:force_original_aspect_ratio=decrease',
                   '-c:v', 'mjpeg', '-threads:v', '1', '-f', 'image2pipe', 'pipe:1'], cwd=cwd)
    if not preview:
        raise RuntimeError('Vorhandenes Cover konnte nicht gelesen werden.')
    return preview


def apic_frame(image):
    # ID3v2.3 APIC: Latin-1 encoding, MIME, front cover type 3, description.
    prefix = b'\0' + image_mime(image).encode('ascii') + b'\0\x03Album cover\0'
    return b'APIC' + (len(prefix) + len(image)).to_bytes(4, 'big') + b'\0\0' + prefix


def attach_in_padding(path, image):
    """Use only verified empty ID3v2.3 padding; never touch audio bytes.

    Return False for unfamiliar headers/padding so the proven FFmpeg remux
    remains available without modifying the encoded audio file.
    """
    frame = apic_frame(image)
    with path.open('r+b') as f:
        header = f.read(10)
        if len(header) != 10 or header[:6] != b'ID3\x03\0\0' or any(b & 128 for b in header[6:]):
            return False
        size = 0
        for b in header[6:]:
            size = (size << 7) | b
        end = 10 + size
        if end >= os.fstat(f.fileno()).st_size:
            return False
        pos = 10
        while pos + 10 <= end:
            f.seek(pos)
            head = f.read(10)
            if head == bytes(10):
                if end - pos < len(frame) + len(image):
                    return False
                f.seek(pos)
                remaining = end - pos
                while remaining:
                    chunk = f.read(min(remaining, 65536))
                    if not chunk or chunk.strip(b'\0'):
                        return False
                    remaining -= len(chunk)
                f.seek(pos)
                f.write(frame)
                f.write(image)
                return True
            if len(head) != 10 or head[:4] == b'APIC' or not all(65 <= b <= 90 or 48 <= b <= 57 for b in head[:4]):
                return False
            length = int.from_bytes(head[4:8], 'big')
            if not length or pos + 10 + length > end:
                return False
            pos += 10 + length
    return False


def publish(temp, directory, stem):
    # Atomic name reservation. For long collision chains, exponential/binary
    # search reduces repeated filesystem calls without an index or cache.
    def candidate(number):
        return directory / (f'{stem}.mp3' if number == 1 else f'{stem} ({number}).mp3')
    def available_from(low):
        high = low * 2
        while candidate(high).exists():
            low, high = high, high * 2
        while high - low > 1:
            middle = (low + high) // 2
            if candidate(middle).exists():
                low = middle
            else:
                high = middle
        return high
    number = 1
    while True:
        output = candidate(number)
        try:
            with output.open('xb'):
                pass
        except FileExistsError:
            number = number + 1 if number < 8 else available_from(number)
            continue
        try:
            os.replace(temp, output)
        except BaseException:
            output.unlink(missing_ok=True)
            raise
        return output


def ensure_output(folder):
    folder = Path(folder).absolute()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        if not folder.is_dir():
            raise NotADirectoryError(str(folder))
        # Check actual create/delete access, not os.access's Windows approximation.
        with tempfile.NamedTemporaryFile(prefix='.letz-write-', dir=folder):
            pass
    except OSError as e:
        raise RuntimeError(f'Gemeinsamer MP3-Ausgabeordner nicht beschreibbar: {folder}: {e}') from e
    return folder


def convert(tools, path, placeholder, threads, update, folder):
    path, folder = Path(path).absolute(), Path(folder).absolute()
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise RuntimeError(f'Gemeinsamer MP3-Ausgabeordner konnte nicht angelegt werden: {folder}: {e}') from e
    # FFmpeg uses an ASCII-only working directory-relative name for temporary outputs.
    # On a path error the alternate source is linked/copied into a private work directory.
    return with_source(path, folder, lambda source, stage: _convert(
        tools, source, path.stem, placeholder, threads, update, folder, stage), allow_temp=False, on_retry=lambda: update(0.0))


def _convert(tools, source, stem, placeholder, threads, update, folder, stage):
    # Use relative input and output names even when the real Windows path is Unicode.
    cwd = stage or folder
    path = source.name if stage else source
    info = inspect_for_conversion(tools, path, stem, cwd=cwd)
    uid = uuid.uuid4().hex
    audio_temp = cwd / f'.letz-{uid}.audio.part.mp3'
    temp = cwd / f'.letz-{uid}.part.mp3'
    cover_temp = cwd / f'.letz-{uid}.cover'
    ffmpeg = tools.exe('ffmpeg')
    cover = info['cover']
    # Freshly read for each conversion; never reuse an analysis result.
    image = extract_cover(tools, path, cover, cwd=cwd) if cover else placeholder.read_bytes()
    padding = len(apic_frame(image)) + len(image) + 10
    # Keep audio-only progress accurate. Reserve the APIC space up front, then
    # write only the tag. Very large or incompatible tags use the original remux.
    cmd = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-nostdin', '-y',
           '-stats_period', '0.25', '-progress', 'pipe:1', '-nostats',
           '-filter_threads', '1', '-filter_complex_threads', '1',
           '-threads', str(threads), '-i', path, '-map', f"0:{info['audio']}",
           '-map_metadata', '0', '-metadata', f"title={info['title']}",
           '-c:a', 'libmp3lame', '-q:a', '0', '-threads:a', str(threads),
           '-id3v2_version', '3']
    def encode(reserve):
        args = cmd + (['-metadata_header_padding', str(padding)] if reserve else []) + ['-f', 'mp3', audio_temp.name]
        with tempfile.TemporaryFile() as errors:
            with subprocess.Popen([str(x) for x in args], stdout=subprocess.PIPE, stderr=errors,
                                  text=True, encoding='utf-8', errors='replace', creationflags=FLAGS, cwd=cwd) as p:
                clock = {}
                for line in p.stdout:
                    key, sep, val = line.strip().partition('=')
                    if sep and key in ('out_time_us', 'out_time_ms'):
                        clock[key] = val
                    elif key == 'progress':
                        try:
                            us = int(clock.get('out_time_us', clock.get('out_time_ms', 'N/A')))
                            update(min(99.9, max(0.0, us / 1_000_000 / info['duration'] * 100)))
                        except ValueError:
                            pass
                        clock.clear()
                code = p.wait()
            if code:
                errors.seek(0, os.SEEK_END)
                errors.seek(max(0, errors.tell() - 1800))
                raise MediaProcessError(errors.read().decode('utf-8', 'replace').strip() or f'FFmpeg Exit {code}')
    try:
        reserve = padding <= 32 * 1024 * 1024
        try:
            encode(reserve)
        except MediaProcessError as e:
            if not reserve or 'metadata_header_padding' not in str(e):
                raise
            reserve = False
            update(0.0)
            encode(False)
        if reserve and attach_in_padding(audio_temp, image):
            finished = audio_temp
        else:
            # Compatible fallback: copy the already encoded audio, never encode twice.
            cover_temp.write_bytes(image)
            run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-nostdin', '-y',
                 '-threads', '1', '-i', audio_temp.name, '-threads', '1', '-i', cover_temp.name,
                 '-map', '0:a:0', '-map', '1:v:0', '-map_metadata', '0', '-c', 'copy',
                 '-disposition:v:0', 'attached_pic', '-id3v2_version', '3',
                 '-metadata:s:v:0', 'title=Album cover', '-metadata:s:v:0', 'comment=Cover (Front)',
                 '-f', 'mp3', temp.name], timeout=None, cwd=cwd)
            finished = temp
        result = probe(tools, finished.name, cwd=cwd)
        streams = result.get('streams', [])
        audio = next((s for s in streams if s.get('codec_name') == 'mp3'), None)
        artwork = next((s for s in streams if s.get('disposition', {}).get('attached_pic') == 1), None)
        if audio is None or artwork is None:
            raise RuntimeError('Ausgabekontrolle: MP3-Audio oder eingebettetes Cover fehlt.')
        actual = positive_duration(audio.get('duration'), result.get('format', {}).get('duration'))
        if abs(actual - info['duration']) > max(0.25, info['duration'] * 0.01):
            raise RuntimeError('Ausgabekontrolle: Audiodauer weicht erheblich von der Quelle ab.')
        # The verified tag contains precisely this freshly extracted image.
        preview = (image if small_cover(artwork) and len(image) <= 512 * 1024 else
                   extract_preview(tools, finished.name, artwork, cwd=cwd)) if cover else None
        return publish(finished, folder, stem), info['title'], preview
    finally:
        audio_temp.unlink(missing_ok=True)
        temp.unlink(missing_ok=True)
        cover_temp.unlink(missing_ok=True)


def inspect_for_conversion(tools, path, stem, cwd=None):
    data = probe(tools, path, cwd=cwd)
    streams = data.get('streams', [])
    audio = next((s for s in streams if s.get('codec_type') == 'audio'), None)
    if not audio:
        raise RuntimeError('Keine Audiospur vorhanden.')
    fmt = data.get('format', {})
    duration = positive_duration(audio.get('duration'), fmt.get('duration'))
    if not duration:
        raise RuntimeError('Audiodauer konnte nicht ermittelt werden.')
    tags = {k.lower(): v for k, v in fmt.get('tags', {}).items()}
    return {'audio': audio['index'], 'duration': duration, 'title': str(tags.get('title') or stem),
            'cover': next((s for s in streams if s.get('codec_type') == 'video' and s.get('disposition', {}).get('attached_pic') == 1), None)}
