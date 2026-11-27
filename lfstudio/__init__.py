"""LF STUDIO DIGITAL — Fábrica de Reels Contábeis e Tributários."""
import os as _os
import shutil as _shutil
from pathlib import Path as _Path

__version__ = "1.0.1"


def _localizar_ffmpeg():
    """Se o FFmpeg não está no PATH, procura em ferramentas/ (instalado pelo INSTALAR.bat) e o adiciona."""
    if _shutil.which("ffmpeg") and _shutil.which("ffprobe"):
        return
    raiz = _Path(_os.environ.get("LFSTUDIO_HOME", _Path(__file__).resolve().parent.parent))
    exe = "ffmpeg.exe" if _os.name == "nt" else "ffmpeg"
    pasta = raiz / "ferramentas"
    if pasta.exists():
        for f in pasta.rglob(exe):
            _os.environ["PATH"] = str(f.parent) + _os.pathsep + _os.environ.get("PATH", "")
            return


_localizar_ffmpeg()
