"""Orquestração: prévia, revisão, aprovação humana e renderização final."""
from __future__ import annotations
import json
import time
from pathlib import Path

from PIL import Image

from . import config as C
from . import modelos as M
from . import projetos as PR
from . import publicacao as PUB
from . import render as RD
from . import revisao as RV

nulo = lambda *_: None


class ErroFluxo(Exception):
    pass


def _lt(p, d, prog):
    return RD.construir_linha_tempo(p, d, prog)


def quadros_chave(p, lt, d: Path):
    ctx = RD.Contexto(p, lt, True)
    ctx.grupos = RD.preparar_legendas(lt)
    qd = d / "quadros"
    qd.mkdir(exist_ok=True)
    for f in qd.glob("*.jpg"):
        f.unlink()
    nomes = []
    for i, ct in enumerate(lt["cenas"]):
        t = ct["t0"] + min(ct["pre"] + ct["fala"] * 0.8 + 0.6, ct["dur"] - 0.05)
        im = RD.quadro(ctx, t).resize((360, 640), Image.LANCZOS)
        n = f"cena{i + 1:02d}.jpg"
        im.save(qd / n, quality=88)
        nomes.append(n)
    return nomes


def gerar_previa(pid: str, progresso=nulo, video=True) -> dict:
    p = PR.carregar(pid)
    d = PR.pasta(pid)
    lt = _lt(p, d, progresso)
    progresso("quadros", 0.0, "Gerando quadros-chave")
    quadros_chave(p, lt, d)
    if video:
        RD.renderizar_video(p, lt, d / "previa.mp4", previa=True, escala=0.5, progresso=progresso)
    rel = RV.revisar(p, lt)
    rel["hash_conteudo"] = M.conteudo_hash(p)
    rel["duracao_real"] = round(lt["total"], 2)
    rel["voz"] = lt["motor_voz"]
    (d / "revisao.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    PR.salvar(p, "prévia gerada")
    progresso("fim", 1.0, "Prévia pronta")
    return rel


def revisao_atual(pid: str) -> dict | None:
    f = PR.pasta(pid) / "revisao.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def aprovar(pid: str, nome: str) -> dict:
    """Aprovação humana: exige prévia da versão atual, sem bloqueios, e nome de quem revisou."""
    p = PR.carregar(pid)
    rel = revisao_atual(pid)
    if not nome.strip():
        raise ErroFluxo("Informe o nome de quem aprova.")
    if not rel or rel.get("hash_conteudo") != M.conteudo_hash(p):
        raise ErroFluxo("Gere e assista à prévia desta versão do roteiro antes de aprovar (houve edição depois da última prévia).")
    if rel["bloqueios"]:
        raise ErroFluxo(f"Há {len(rel['bloqueios'])} pendência(s) bloqueante(s) na revisão. Corrija antes de aprovar.")
    p["aprovacao"] = {"aprovado": True, "por": nome.strip(), "data": time.strftime("%d/%m/%Y %H:%M"),
                      "hash": M.conteudo_hash(p)}
    return PR.salvar(p, f"APROVADO por {nome.strip()}")


def revogar(pid: str) -> dict:
    p = PR.carregar(pid)
    p["aprovacao"] = {"aprovado": False, "por": "", "data": "", "hash": ""}
    return PR.salvar(p, "aprovação revogada")


def renderizar_final(pid: str, progresso=nulo) -> dict:
    p = PR.carregar(pid)
    ap = p["aprovacao"]
    if not ap.get("aprovado") or ap.get("hash") != M.conteudo_hash(p):
        raise ErroFluxo("Versão final bloqueada: o roteiro precisa de aprovação humana (e não pode ter sido editado depois).")
    d = PR.pasta(pid)
    saida = d / "saida"
    saida.mkdir(exist_ok=True)
    lt = _lt(p, d, progresso)
    mp4 = saida / "reel.mp4"
    RD.renderizar_video(p, lt, mp4, previa=False, escala=1.0, progresso=progresso)
    progresso("revisao", 0.0, "Revisão automática do arquivo final")
    rel = RV.revisar(p, lt, mp4, saida)
    rel["hash_conteudo"] = M.conteudo_hash(p)
    (saida / "relatorio_revisao.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    ctx = RD.Contexto(p, lt)
    PUB.gerar_capa(p, saida / "capa.png", ctx)
    leg = p.get("legenda") or PUB.legenda(p)
    (saida / "legenda.txt").write_text(leg, encoding="utf-8")
    (saida / "seo.json").write_text(json.dumps(PUB.seo(p), ensure_ascii=False, indent=1), encoding="utf-8")
    (saida / "hashtags.txt").write_text(" ".join(PUB.hashtags(p)), encoding="utf-8")
    (saida / "aprovacao.txt").write_text(
        f"Aprovado por: {ap['por']}\nData: {ap['data']}\nHash do conteúdo: {ap['hash']}\n"
        f"Voz: {lt['motor_voz']}\nGerado por LF STUDIO DIGITAL\n", encoding="utf-8")
    PR.salvar(p, "versão final renderizada")
    progresso("fim", 1.0, "Reel final pronto")
    return {"arquivo": str(mp4), "revisao": rel}
