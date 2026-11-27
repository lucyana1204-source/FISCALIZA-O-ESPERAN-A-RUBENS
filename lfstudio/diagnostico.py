"""Verificação do ambiente (usada pelo instalador e pelo suporte)."""
import shutil
import subprocess
import sys

from . import config as C
from . import voz as V


def executar() -> int:
    ok = True
    print(f"Python: {sys.version.split()[0]}")
    for nome in ("ffmpeg", "ffprobe"):
        p = shutil.which(nome)
        print(f"{nome}: {'OK ' + p if p else 'NÃO ENCONTRADO'}")
        ok &= bool(p)
    for m in ("PIL", "numpy"):
        try:
            __import__(m)
            print(f"{m}: OK")
        except ImportError:
            print(f"{m}: NÃO INSTALADO")
            ok = False
    motor = V.motor_disponivel()
    print(f"Voz: {motor}" + ("" if motor in ("kokoro", "sapi", "piper") else "  (voz de teste ou ausente: rode o instalador)"))
    ok &= motor != "nenhum"
    try:
        from .util import caminho_fonte
        print("Fonte:", caminho_fonte(True))
    except Exception as e:  # noqa: BLE001
        print("Fonte Arial: NÃO ENCONTRADA", e)
        ok = False
    print("Logotipo:", "carregado" if any(C.PASTA_LOGO.glob("*.*")) else "não carregado (aba Marca)")
    print("Fotografias:", len(list(C.PASTA_FOTOS.glob("*.*"))))
    print("\nTUDO PRONTO." if ok else "\nHá itens a corrigir (veja acima).")
    return 0 if ok else 1


def piloto() -> int:
    from . import pipeline as PL, projetos as PR, roteiro as RT
    txt = (C.PASTA_EXEMPLOS / "piloto_reforma_2027.json").read_text(encoding="utf-8")
    p = PR.salvar(RT.importar_texto(txt), "criado (piloto, linha de comando)")
    print("Projeto:", p["id"])
    PL.gerar_previa(p["id"], lambda e, f, m: print(f"  {m}") if e != "video" or int(f * 100) % 20 == 0 else None)
    print("Prévia em:", PR.pasta(p["id"]) / "previa.mp4")
    return 0
