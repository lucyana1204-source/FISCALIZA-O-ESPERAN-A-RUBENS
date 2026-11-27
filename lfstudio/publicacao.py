"""Capa, legenda, SEO e hashtags."""
from __future__ import annotations
import re
import unicodedata
from pathlib import Path
from PIL import Image, ImageDraw

from . import config as C
from .util import Tela, fonte, ajustar

BASE_TAGS = ["#contabilidade", "#contador", "#tributario", "#empresas", "#empreendedorismo", "#gestaoempresarial"]
MAPA_TAGS = {
    "reforma tribut": ["#ReformaTributaria", "#IBS", "#CBS", "#ImpostoSeletivo", "#TransicaoTributaria", "#LC214"],
    "simples": ["#SimplesNacional", "#MEI", "#PequenasEmpresas"],
    "irpf": ["#IRPF", "#ImpostoDeRenda", "#DeclaracaoIR"],
    "folha": ["#FolhaDePagamento", "#eSocial", "#DepartamentoPessoal"],
    "bpo": ["#BPOFinanceiro", "#FluxoDeCaixa", "#GestaoFinanceira"],
    "nota fiscal": ["#NotaFiscal", "#NFSe", "#NFe"],
    "lucro": ["#LucroPresumido", "#LucroReal", "#PlanejamentoTributario"],
    "cbs": ["#CBS"], "ibs": ["#IBS"],
}


def _sem_acento(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def hashtags(p: dict, maximo=15) -> list[str]:
    ja = list(p.get("hashtags") or [])
    base = _sem_acento(p.get("tema", "") + " " + p.get("titulo", "") + " " + " ".join(c.get("narracao", "") for c in p["cenas"]))
    for chave, tags in MAPA_TAGS.items():
        if chave in base:
            ja += tags
    ja += BASE_TAGS + ["#LucyanaFigueira"]
    vistos, out = set(), []
    for t in ja:
        k = t.lower()
        if k not in vistos:
            vistos.add(k)
            out.append(t)
    return out[:maximo]


def legenda(p: dict) -> str:
    c0 = p["cenas"][0] if p["cenas"] else {}
    gancho = c0.get("titulo") or p.get("titulo", "")
    pontos = [c.get("titulo", "") for c in p["cenas"][1:-1] if c.get("titulo") and c["tipo"] != "fonte"]
    linhas = [gancho.rstrip(".") + ".", ""]
    if pontos:
        linhas += ["No vídeo:"] + [f"• {t}" for t in pontos[:4]] + [""]
    if p.get("fontes"):
        linhas.append("Fontes oficiais consultadas:")
        for f in p["fontes"]:
            seg = f"• {f['norma']}" + (f" — {f['url']}" if f.get("url") else "") + (f" (consulta em {f['consulta']})" if f.get("consulta") else "")
            linhas.append(seg)
        linhas.append("")
    linhas.append("Quer saber como isso afeta o seu negócio? Chame no WhatsApp" + (f" {C.MARCA['whatsapp']}." if p.get("mostrar_whatsapp", True) else " pelo direct."))
    linhas += ["", "Lucyana Figueira — Conselheira Contábil | Contadora | Tributarista", C.MARCA["aviso"],
               "Conteúdo informativo; cada caso deve ser analisado individualmente.", "", " ".join(hashtags(p))]
    return "\n".join(linhas)


def seo(p: dict) -> dict:
    texto = _sem_acento(p.get("titulo", "") + " " + " ".join(c.get("narracao", "") for c in p["cenas"]))
    stop = set("de da do das dos para por com uma um que em na no nas nos ao aos as os se sua seu mais mas como entre sobre quando ainda vez voce e o a ou ja nao so".split())
    freq = {}
    for w in re.findall(r"[a-z0-9]{4,}", texto):
        if w not in stop:
            freq[w] = freq.get(w, 0) + 1
    palavras = [w for w, _ in sorted(freq.items(), key=lambda x: -x[1])[:10]]
    titulo = p.get("titulo", "")
    return {
        "titulo_seo": (titulo + " | Lucyana Figueira")[:100],
        "descricao_curta": (p["cenas"][0].get("narracao", "") if p["cenas"] else "")[:150],
        "palavras_chave": palavras,
        "texto_alternativo": f"Vídeo vertical sobre: {titulo}. Apresentado por Lucyana Figueira, contadora e tributarista.",
        "melhor_horario_sugerido": "Terça a quinta, 11h–13h ou 18h–20h (teste e ajuste com as métricas do perfil)",
    }


def gerar_capa(p: dict, destino: Path, ctx) -> Path:
    """Capa 1080x1920 com o título dentro da área central (visível também no recorte 4:5 e 1:1 do perfil)."""
    img = ctx.fundo(2.0)
    tela = Tela(img)
    tela.d.rectangle((C.MARGEM, 470, C.LARGURA - C.MARGEM, 478), fill=C.DOURADO + (255,))
    titulo = (p["cenas"][0].get("titulo") if p["cenas"] and p["cenas"][0].get("titulo") else p.get("titulo", ""))
    f, linhas, _ = ajustar(titulo, C.LARGURA - 2 * C.MARGEM, 520, 120, 58)
    h = int(len(linhas) * f.size * 1.2)
    y = 560
    dest = [w.lower().strip(".,!?") for w in (p["cenas"][0].get("destaque", "") if p["cenas"] else "").split()]
    # reaproveita o desenho palavra a palavra com destaque dourado
    lh = int(f.size * 1.2)
    for li, l in enumerate(linhas):
        ws = l.split()
        esp = f.getlength(" ")
        tot = sum(f.getlength(w) for w in ws) + esp * (len(ws) - 1)
        x = C.LARGURA / 2 - tot / 2
        for w in ws:
            cor = C.DOURADO_CLARO if w.lower().strip(".,!?") in dest else C.BRANCO
            tela.texto((x, y + li * lh), w, f, cor, 1.0, sombra=True)
            x += f.getlength(w) + esp
    tela.d.rectangle((C.MARGEM, y + h + 40, C.MARGEM + 320, y + h + 48), fill=C.DOURADO + (255,))
    tela.texto((C.MARGEM, y + h + 90), "Conteúdo contábil e tributário", fonte(40, False), C.BRANCO, 0.9)
    from .render import desenhar_moldura
    desenhar_moldura(tela, ctx, 0.0, False)
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino)
    return destino
