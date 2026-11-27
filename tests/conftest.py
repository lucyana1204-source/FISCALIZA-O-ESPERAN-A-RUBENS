import os
import sys
import tempfile
from pathlib import Path

_home = tempfile.mkdtemp(prefix="lfstudio_test_")
os.environ["LFSTUDIO_HOME"] = _home
for d in ("projetos", "assets/logo", "assets/fotos", "assets/musica", "biblioteca/cenas"):
    Path(_home, d).mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
