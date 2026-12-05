"""Install the locale for embedded HTML and JavaScript before loading the page."""
import json
from pathlib import Path
from .language import language


def configure_web_locale(page, server):
    server.ui_language = language()
    if language() != "en":
        return
    from PySide6.QtWebEngineCore import QWebEngineScript
    catalog = json.loads(Path(__file__).with_name("web_en.json").read_text(encoding="utf-8"))
    script = QWebEngineScript()
    script.setName("LETZ_FETZ-language")
    script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentCreation)
    script.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld.value)
    script.setRunsOnSubFrames(False)
    script.setSourceCode("(()=>{const strings="+json.dumps(catalog,ensure_ascii=True)+";window.letzT=s=>Object.prototype.hasOwnProperty.call(strings,s)?strings[s]:s;})();")
    page.scripts().insert(script)
