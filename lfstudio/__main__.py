import argparse
import sys


def main():
    ap = argparse.ArgumentParser(prog="lfstudio", description="LF STUDIO DIGITAL")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("abrir", help="abre a interface (padrão)")
    s.add_argument("--porta", type=int, default=8765)
    s.add_argument("--sem-navegador", action="store_true")
    sub.add_parser("diagnostico", help="verifica as dependências")
    pi = sub.add_parser("piloto", help="gera a prévia do Reel piloto pela linha de comando")
    pi.add_argument("--final", action="store_true", help="(exige aprovação registrada)")
    a = ap.parse_args()
    if a.cmd == "diagnostico":
        from .diagnostico import executar
        sys.exit(executar())
    if a.cmd == "piloto":
        from .diagnostico import piloto
        sys.exit(piloto())
    from .servidor import iniciar
    iniciar(getattr(a, "porta", 8765), not getattr(a, "sem_navegador", False))


if __name__ == "__main__":
    main()
