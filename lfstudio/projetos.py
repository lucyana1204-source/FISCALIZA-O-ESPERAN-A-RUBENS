"""Armazenamento de projetos (histórico) e biblioteca de cenas reutilizáveis."""
from __future__ import annotations
import json
import re
import shutil
import time
from pathlib import Path

from . import config as C
from . import modelos as M


def pasta(pid: str) -> Path:
    if not re.fullmatch(r"[\w\-]+", pid):
        raise ValueError("id inválido")
    return C.PASTA_PROJETOS / pid


def salvar(p: dict, evento: str | None = None) -> dict:
    p = M.normalizar(p)
    d = pasta(p["id"])
    d.mkdir(parents=True, exist_ok=True)
    # qualquer edição depois da aprovação invalida a aprovação
    ap = p["aprovacao"]
    if ap.get("aprovado") and ap.get("hash") != M.conteudo_hash(p):
        p["aprovacao"] = {"aprovado": False, "por": "", "data": "", "hash": ""}
        evento = (evento or "edição") + " (aprovação anterior invalidada)"
    p["modificado_em"] = time.strftime("%Y-%m-%d %H:%M:%S")
    if evento:
        p.setdefault("historico", []).append({"quando": p["modificado_em"], "evento": evento})
    (d / "projeto.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def carregar(pid: str) -> dict:
    return M.normalizar(json.loads((pasta(pid) / "projeto.json").read_text(encoding="utf-8")))


def listar() -> list[dict]:
    out = []
    for f in sorted(C.PASTA_PROJETOS.glob("*/projeto.json"), reverse=True):
        try:
            p = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        d = f.parent
        out.append({
            "id": p.get("id", d.name), "titulo": p.get("titulo", ""), "duracao": p.get("duracao"),
            "criado_em": p.get("criado_em", ""), "modificado_em": p.get("modificado_em", ""),
            "aprovado": bool(p.get("aprovacao", {}).get("aprovado")),
            "tem_previa": (d / "previa.mp4").exists(), "tem_final": (d / "saida" / "reel.mp4").exists(),
            "eventos": len(p.get("historico", [])),
        })
    out.sort(key=lambda x: x["modificado_em"] or x["criado_em"], reverse=True)
    return out


def duplicar(pid: str) -> dict:
    p = carregar(pid)
    p["id"] = M.novo_id()
    p["titulo"] += " (cópia)"
    p["aprovacao"] = {"aprovado": False, "por": "", "data": "", "hash": ""}
    p["historico"] = []
    p["criado_em"] = time.strftime("%Y-%m-%d %H:%M:%S")
    return salvar(p, f"duplicado de {pid}")


def excluir(pid: str):
    shutil.rmtree(pasta(pid), ignore_errors=True)


# ------------------------------------------------------------ biblioteca de cenas
def biblioteca() -> list[dict]:
    out = []
    for f in sorted(C.PASTA_BIBLIOTECA.glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            out.append({"arquivo": f.stem, "nome": d.get("nome", f.stem), "descricao": d.get("descricao", ""),
                        "tipo": d["cena"]["tipo"]})
        except Exception:
            pass
    return out


def cena_da_biblioteca(arquivo: str) -> dict:
    d = json.loads((C.PASTA_BIBLIOTECA / f"{re.sub(r'[^\w-]', '', arquivo)}.json").read_text(encoding="utf-8"))
    c = d["cena"]
    c["id"] = M.novo_id("c")
    return M.normalizar({"cenas": [c]})["cenas"][0]


def salvar_na_biblioteca(nome: str, descricao: str, cena: dict) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", nome.lower()).strip("_") or "cena"
    C.PASTA_BIBLIOTECA.mkdir(parents=True, exist_ok=True)
    c = {k: v for k, v in cena.items() if k != "id"}
    (C.PASTA_BIBLIOTECA / f"{slug}.json").write_text(
        json.dumps({"nome": nome, "descricao": descricao, "cena": c}, ensure_ascii=False, indent=1), encoding="utf-8")
    return slug
