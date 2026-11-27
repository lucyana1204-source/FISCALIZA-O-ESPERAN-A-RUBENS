"""Biblioteca de cenas animadas. Cada função desenha um quadro no instante `t` (segundos desde o início da cena)."""
from __future__ import annotations
import re
from PIL import Image
from . import config as C
from . import icones
from .util import (Tela, fonte, ajustar, quebrar, ease_out, ease_in_out, ease_back, prog, lerp,
                   cor_alfa, medir)

X0, X1 = C.MARGEM, C.LARGURA - C.MARGEM
LARG = X1 - X0
Y_TOP, Y_BAS = 440, 1200


def rev(t, i=0, base=0.25, passo=0.2, dur=0.55):
    return ease_out(prog(t, base + i * passo, dur))


def cabecalho(tela: Tela, titulo: str, t: float):
    if not titulo:
        return
    a = rev(t, 0, 0.05)
    f, linhas, ok = ajustar(titulo.upper(), LARG, 100, 46, 32)
    if not ok:
        tela.aviso(f"Título longo demais: {titulo[:40]}")
    y = 310 + int((1 - a) * -24)
    tela.bloco(X0, y, linhas, f, C.DOURADO, a, caixa_max=(X0, 300, X1, 410))
    ly = y + int(len(linhas) * f.size * 1.18) + 8
    larg = int(lerp(0, min(300, LARG), ease_out(prog(t, 0.2, 0.7))))
    tela.d.rectangle((X0, ly, X0 + larg, ly + 6), fill=C.DOURADO + (255,))


# ---------------------------------------------------------------- gancho
def gancho(tela, c, t, dur, ctx):
    texto = c.get("titulo") or c.get("narracao", "")
    dest = [w.lower().strip(".,!?:;") for w in (c.get("destaque") or "").split()]
    f, linhas, ok = ajustar(texto, LARG, 760, 124, 56)
    if not ok:
        tela.aviso("Gancho longo demais para a tela.")
    lh = int(f.size * 1.2)
    h = len(linhas) * lh
    y0 = 760 - h // 2
    # ícone de impacto
    ia = rev(t, 0, 0.05, dur=0.6)
    icones.colar(tela.img, "alerta" if "?" not in texto else "lupa", (C.LARGURA // 2 - 70, y0 - 220 + int((1 - ia) * 40)), 140, C.DOURADO, ia)
    n = 0
    for li, linha in enumerate(linhas):
        palavras = linha.split()
        espaco = f.getlength(" ")
        larg_tot = sum(f.getlength(w) for w in palavras) + espaco * (len(palavras) - 1)
        x = C.LARGURA / 2 - larg_tot / 2
        for w in palavras:
            a = ease_out(prog(t, 0.25 + n * 0.11, 0.35))
            cor = C.DOURADO_CLARO if w.lower().strip(".,!?:;") in dest else C.BRANCO
            tela.texto((x, y0 + li * lh + int((1 - a) * 36)), w, f, cor, a, sombra=True, caixa_max=(X0, 0, X1, 1920))
            x += f.getlength(w) + espaco
            n += 1
    fim = 0.25 + n * 0.11 + 0.2
    larg = int(lerp(0, 520, ease_out(prog(t, fim, 0.7))))
    cx = C.LARGURA // 2
    tela.d.rectangle((cx - larg // 2, y0 + h + 28, cx + larg // 2, y0 + h + 36), fill=C.DOURADO + (255,))
    if c.get("subtitulo"):
        b = ease_out(prog(t, fim + 0.5, 0.6))
        tela.texto_ajustado((X0, y0 + h + 60, X1, min(y0 + h + 200, 1240)), c["subtitulo"], 52, 32, C.DOURADO_CLARO, b, valign="top")


# ---------------------------------------------------------------- texto
def texto(tela, c, t, dur, ctx):
    cabecalho(tela, c.get("titulo", ""), t)
    y = Y_TOP
    if c.get("destaque"):
        a = rev(t, 0, 0.3, dur=0.7)
        tela.caixa_arred((X0, y, X1, y + 260), 28, fill=(255, 255, 255, int(22 * a)), outline=C.DOURADO + (int(200 * a),), largura=3)
        tela.texto_ajustado((X0 + 30, y + 20, X1 - 30, y + 240), c["destaque"], 100, 44, C.DOURADO_CLARO, a,
                            alinhar="center", valign="middle", sombra=True)
        y += 310
    for i, it in enumerate(c.get("itens", [])):
        a = rev(t, i, 0.7, 0.35)
        txt = it if isinstance(it, str) else it.get("texto", "")
        tela.d.ellipse((X0, y + 18 + int((1 - a) * 20), X0 + 22, y + 40 + int((1 - a) * 20)), fill=C.DOURADO + (int(255 * a),))
        fim = tela.texto_ajustado((X0 + 52, y + int((1 - a) * 20), X1, y + 150), txt, 56, 34, C.BRANCO, a, alinhar="left")
        y = max(fim, y + 80) + 30
    if not c.get("destaque") and not c.get("itens"):
        a = rev(t, 0, 0.3)
        tela.texto_ajustado((X0, Y_TOP + 60, X1, Y_BAS - 100), c.get("narracao", ""), 70, 38, C.BRANCO, a, alinhar="left")


# ---------------------------------------------------------------- número
def _parse_num(s: str):
    s = str(s).strip()
    dec = len(s.split(",")[1]) if "," in s else (len(s.split(".")[1]) if re.fullmatch(r"\d+\.\d{1,2}", s) else 0)
    try:
        v = float(s.replace(".", "").replace(",", ".")) if "," in s else float(s)
    except ValueError:
        return None, 0
    return v, dec


def _fmt(v, dec):
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def numero(tela, c, t, dur, ctx):
    cabecalho(tela, c.get("titulo", ""), t)
    v, dec = _parse_num(c.get("valor", "0"))
    a = rev(t, 0, 0.2, dur=0.6)
    prog_n = ease_in_out(prog(t, 0.4, 1.5))
    if v is None:
        s = str(c.get("valor", ""))
    else:
        s = _fmt(v * prog_n, dec)
    s = f"{c.get('prefixo','')}{' ' if str(c.get('prefixo','')).strip()=='R$' else ''}{s}{c.get('sufixo','')}"
    cy = 760
    tela.caixa_arred((X0, cy - 270, X1, cy + 190), 40, fill=(255, 255, 255, int(20 * a)), outline=C.DOURADO + (int(220 * a),), largura=4)
    # largura reservada pelo valor final, para o número não "pular" durante a contagem
    final = f"{c.get('prefixo','')}{_fmt(v, dec) if v is not None else c.get('valor','')}{c.get('sufixo','')}"
    f, _, ok = ajustar(final, X1 - X0 - 60, 200, 260, 70)
    tela.texto((C.LARGURA / 2, cy - 90), s, f, C.DOURADO_CLARO, a, "mm", sombra=True, caixa_max=(X0, 0, X1, 1920))
    if c.get("rotulo"):
        b = rev(t, 0, 1.0, dur=0.6)
        tela.texto_ajustado((X0 + 40, cy + 30, X1 - 40, cy + 170), c["rotulo"], 52, 32, C.BRANCO, b, valign="middle")


# ---------------------------------------------------------------- lista
def lista(tela, c, t, dur, ctx):
    cabecalho(tela, c.get("titulo", ""), t)
    itens = [i if isinstance(i, dict) else {"icone": "check", "texto": str(i)} for i in c.get("itens", [])][:6]
    if not itens:
        return
    n = len(itens)
    alt = min(190, (Y_BAS - Y_TOP) // n - 18)
    for i, it in enumerate(itens):
        a = rev(t, i, 0.35, 0.4, 0.5)
        y = Y_TOP + i * (alt + 18)
        dx = int((1 - a) * 120)
        tela.caixa_arred((X0 + dx, y, X1 + dx, y + alt), 26, fill=(255, 255, 255, int(24 * a)), outline=C.DOURADO + (int(150 * a),), largura=2)
        d = min(100, alt - 30)
        tela.d.ellipse((X0 + dx + 24, y + (alt - d) // 2, X0 + dx + 24 + d, y + (alt - d) // 2 + d), fill=C.AZUL_3 + (int(255 * a),), outline=C.DOURADO + (int(255 * a),), width=3)
        isz = int(d * 0.58)
        icones.colar(tela.img, it.get("icone", "check"), (X0 + dx + 24 + (d - isz) // 2, y + (alt - d) // 2 + (d - isz) // 2), isz, C.DOURADO_CLARO, a)
        tela.texto_ajustado((X0 + dx + 24 + d + 28, y + 14, X1 + dx - 24, y + alt - 14), it.get("texto", ""), 50, 30, C.BRANCO, a,
                            alinhar="left", valign="middle")


# ---------------------------------------------------------------- tabela
def tabela(tela, c, t, dur, ctx):
    cabecalho(tela, c.get("titulo", ""), t)
    cols = c.get("colunas") or []
    linhas = c.get("linhas") or []
    nc = max(len(cols), max((len(l) for l in linhas), default=0), 1)
    cols = (cols + [""] * nc)[:nc]
    pesos = []
    for j in range(nc):
        m = max([len(cols[j])] + [len(l[j]) if j < len(l) else 0 for l in linhas] + [4])
        pesos.append(min(m, 28) ** 0.8)
    soma = sum(pesos)
    larg_col = [int(LARG * p / soma) for p in pesos]
    alt_l = min(130, (Y_BAS - Y_TOP - 110) // max(len(linhas), 1))
    # cabeçalho
    a = rev(t, 0, 0.3)
    tela.caixa_arred((X0, Y_TOP, X1, Y_TOP + 100), 18, fill=C.AZUL_3 + (int(255 * a),), outline=C.DOURADO + (int(255 * a),), largura=2)
    x = X0
    for j in range(nc):
        tela.texto_ajustado((x + 14, Y_TOP + 8, x + larg_col[j] - 14, Y_TOP + 92), cols[j], 40, 24, C.DOURADO_CLARO, a, valign="middle", alinhar="center")
        x += larg_col[j]
    for i, l in enumerate(linhas[:8]):
        a = rev(t, i, 0.6, 0.3, 0.45)
        y = Y_TOP + 112 + i * (alt_l + 8) + int((1 - a) * 40)
        tela.caixa_arred((X0, y, X1, y + alt_l), 14, fill=((255, 255, 255, int(34 * a)) if i % 2 == 0 else (255, 255, 255, int(12 * a))))
        x = X0
        for j in range(nc):
            txt = l[j] if j < len(l) else ""
            tela.texto_ajustado((x + 14, y + 6, x + larg_col[j] - 14, y + alt_l - 6), txt, 42, 24, C.BRANCO, a, valign="middle", alinhar="center")
            x += larg_col[j]


# ---------------------------------------------------------------- gráfico
def grafico(tela, c, t, dur, ctx):
    cabecalho(tela, c.get("titulo", ""), t)
    dados = c.get("dados") or []
    if not dados:
        return
    mx = max((d.get("valor", 0) or 0) for d in dados) or 1
    n = len(dados[:6])
    alt = min(200, (Y_BAS - Y_TOP) // n - 10)
    suf = c.get("sufixo", "")
    for i, d in enumerate(dados[:6]):
        a = rev(t, i, 0.35, 0.3, 0.4)
        y = Y_TOP + i * (alt + 10)
        tela.texto_ajustado((X0, y, X1, y + 56), d.get("rotulo", ""), 40, 26, C.BRANCO, a, alinhar="left")
        barra = int((LARG - 190) * ((d.get("valor", 0) or 0) / mx) * ease_out(prog(t, 0.5 + i * 0.3, 1.0)))
        y2 = y + 66
        tela.caixa_arred((X0, y2, X1 - 190, y2 + alt - 80), 14, fill=(255, 255, 255, int(22 * a)))
        if barra > 4:
            tela.caixa_arred((X0, y2, X0 + max(barra, 20), y2 + alt - 80), 14, fill=C.DOURADO + (int(255 * a),))
        v = (d.get("valor", 0) or 0) * ease_out(prog(t, 0.5 + i * 0.3, 1.0))
        dec = 1 if float(d.get("valor", 0) or 0) % 1 else 0
        tela.texto((X1, y2 + (alt - 80) // 2), f"{_fmt(v, dec)}{suf}", fonte(54), C.DOURADO_CLARO, a, "rm", caixa_max=(X0, 0, X1, 1920))


# ---------------------------------------------------------------- linha do tempo
def linha_tempo(tela, c, t, dur, ctx):
    cabecalho(tela, c.get("titulo", ""), t)
    marcos = (c.get("marcos") or [])[:5]
    if not marcos:
        return
    n = len(marcos)
    passo = min(200, (Y_BAS - Y_TOP) // n)
    xl = X0 + 250
    topo = Y_TOP + 40
    base = topo + (n - 1) * passo
    cresc = ease_in_out(prog(t, 0.2, 0.9 + n * 0.2))
    tela.d.rectangle((xl - 3, topo, xl + 3, topo + int((base - topo) * cresc)), fill=C.DOURADO + (255,))
    for i, m in enumerate(marcos):
        a = rev(t, i, 0.45, 0.35, 0.45)
        y = topo + i * passo
        r = 17
        tela.d.ellipse((xl - r, y - r, xl + r, y + r), fill=C.AZUL + (255,), outline=C.DOURADO + (int(255 * a),), width=5)
        if a > 0.2:
            tela.d.ellipse((xl - 7, y - 7, xl + 7, y + 7), fill=C.DOURADO + (int(255 * a),))
        tela.texto_ajustado((X0, y - 40, xl - 40, y + 40), m.get("data", ""), 54, 28, C.DOURADO_CLARO, a, alinhar="right", valign="middle")
        tela.texto_ajustado((xl + 44, y - passo // 2 + 10, X1, y + passo // 2 - 10), m.get("texto", ""), 40, 26, C.BRANCO, a, alinhar="left", valign="middle")


# ---------------------------------------------------------------- comparativo
def comparativo(tela, c, t, dur, ctx):
    cabecalho(tela, c.get("titulo", ""), t)
    alt = (Y_BAS - Y_TOP - 90) // 2
    for k, (ch, tit, cor, borda) in enumerate((("esq", c.get("esq_titulo", "Antes"), (255, 255, 255, 18), C.CINZA),
                                                ("dir", c.get("dir_titulo", "Depois"), (201, 162, 75, 40), C.DOURADO))):
        a = rev(t, k * 2, 0.3, 0.35, 0.55)
        y = Y_TOP + k * (alt + 90)
        dx = int((1 - a) * (-120 if k == 0 else 120))
        fill = (cor[0], cor[1], cor[2], int(cor[3] * a))
        tela.caixa_arred((X0 + dx, y, X1 + dx, y + alt), 28, fill=fill, outline=tuple(borda[:3]) + (int(220 * a),), largura=3)
        tela.texto((X0 + dx + 34, y + 20), tit.upper(), fonte(42), C.DOURADO_CLARO if k else C.CINZA, a, "la")
        itens = c.get(ch, []) or []
        yy = y + 90
        for i, it in enumerate(itens[:5]):
            b = rev(t, k * 2 + 1, 0.6 + i * 0.1, 0.2, 0.4)
            fim = tela.texto_ajustado((X0 + dx + 34, yy, X1 + dx - 30, yy + (alt - 100) // max(len(itens), 1)), "• " + str(it), 44, 26, C.BRANCO, b, alinhar="left", valign="middle")
            yy += (alt - 100) // max(len(itens), 1)
    ia = rev(t, 1, 0.5, dur=0.5)
    cx = C.LARGURA // 2
    tela.d.ellipse((cx - 38, Y_TOP + alt + 5, cx + 38, Y_TOP + alt + 85), fill=C.DOURADO + (int(255 * ia),))
    tela.d.polygon([(cx - 18, Y_TOP + alt + 30), (cx + 18, Y_TOP + alt + 30), (cx, Y_TOP + alt + 62)], fill=C.AZUL + (int(255 * ia),))


# ---------------------------------------------------------------- foto
def foto(tela, c, t, dur, ctx):
    w, h = 700, 700
    x, y = (C.LARGURA - w) // 2, 350
    a = rev(t, 0, 0.1, dur=0.7)
    tela.caixa_arred((x - 10, y - 10 + int((1 - a) * 30), x + w + 10, y + h + 10 + int((1 - a) * 30)), 36, outline=C.DOURADO + (int(255 * a),), largura=6)
    img = ctx.foto(c.get("foto", ""), w, h, zoom=1.0 + 0.05 * prog(t, 0, max(dur, 1)))
    if img is not None:
        m = ctx.mascara(w, h, 30)
        if a < 1:
            m = m.point(lambda v: int(v * a))
        tela.img.paste(img, (x, y + int((1 - a) * 30)), m)
    else:
        tela.caixa_arred((x, y, x + w, y + h), 30, fill=C.AZUL_2 + (255,))
        tela.texto((C.LARGURA // 2, y + h // 2), "LF", fonte(260), C.DOURADO, a, "mm")
    frase = c.get("frase") or c.get("titulo", "")
    b = rev(t, 0, 0.6, dur=0.6)
    tela.texto_ajustado((X0, y + h + 40, X1, 1240), frase, 52, 30, C.BRANCO, b, alinhar="center", valign="middle", sombra=True)


# ---------------------------------------------------------------- fonte
def fonte_(tela, c, t, dur, ctx):
    cabecalho(tela, c.get("titulo") or "Fontes oficiais consultadas", t)
    fontes = ctx.projeto.get("fontes", [])[:4]
    if not fontes:
        tela.texto_ajustado((X0, Y_TOP, X1, Y_BAS), "Nenhuma fonte cadastrada.", 50, 30, C.CINZA, 1.0)
        return
    alt = min(260, (Y_BAS - Y_TOP) // len(fontes) - 16)
    compacto = alt < 215
    for i, fo in enumerate(fontes):
        a = rev(t, i, 0.35, 0.35, 0.5)
        y = Y_TOP + i * (alt + 16)
        tela.caixa_arred((X0, y, X1, y + alt), 24, fill=(255, 255, 255, int(24 * a)), outline=C.DOURADO + (int(160 * a),), largura=2)
        ftit, fdes, frod = (fonte(38), (30, 22), fonte(23, False)) if compacto else (fonte(48), (36, 24), fonte(26, False))
        tela.texto_ajustado((X0 + 26, y + 10, X1 - 26, y + 10 + int(ftit.size * 1.5)), fo.get("norma", ""), ftit.size, 22, C.DOURADO_CLARO, a, alinhar="left")
        topo_desc = y + 14 + int(ftit.size * 1.35)
        tela.texto_ajustado((X0 + 26, topo_desc, X1 - 26, y + alt - (34 if compacto else 82)), fo.get("descricao", ""), fdes[0], fdes[1], C.BRANCO, a, alinhar="left")
        url = re.sub(r"^https?://(www\.)?", "", fo.get("url", "")).rstrip("/")
        cons = ("Consulta em: " + fo["consulta"]) if fo.get("consulta") else ""
        if compacto:
            partes = [x for x in (cons, url) if x]
            linha = "  ·  ".join(partes)
            while linha and frod.getlength(linha) > LARG - 52 and len(linha) > 10:
                linha = linha[:-2]
            if linha:
                tela.texto((X0 + 26, y + alt - 32), linha, frod, C.CINZA, a, "la", caixa_max=(X0, 0, X1, 1920))
        else:
            while url and frod.getlength(url) > LARG - 60 and len(url) > 10:
                url = url[:-2]
            if url:
                tela.texto((X0 + 30, y + alt - 76), url, frod, C.CINZA, a, "la", caixa_max=(X0, 0, X1, 1920))
            if cons:
                tela.texto((X0 + 30, y + alt - 42), cons, frod, C.DOURADO_CLARO, a, "la", caixa_max=(X0, 0, X1, 1920))


# ---------------------------------------------------------------- CTA
def cta(tela, c, t, dur, ctx):
    a = rev(t, 0, 0.1, dur=0.7)
    logo = ctx.logo_grande(780, 260)
    cy = 470
    if logo is not None:
        tela.img.paste(logo, ((C.LARGURA - logo.width) // 2, cy + int((1 - a) * 30)), logo)
    else:
        tela.d.ellipse((C.LARGURA // 2 - 130, cy, C.LARGURA // 2 + 130, cy + 260), outline=C.DOURADO + (int(255 * a),), width=8)
        tela.texto((C.LARGURA // 2, cy + 130), "LF", fonte(150), C.DOURADO, a, "mm")
    b = rev(t, 0, 0.4, dur=0.6)
    tela.texto_ajustado((X0, 800, X1, 1010), c.get("chamada") or c.get("titulo", ""), 78, 40, C.BRANCO, b, valign="middle", sombra=True)
    ln = int(lerp(0, 420, ease_out(prog(t, 0.8, 0.7))))
    tela.d.rectangle((C.LARGURA // 2 - ln // 2, 1030, C.LARGURA // 2 + ln // 2, 1036), fill=C.DOURADO + (255,))
    d = rev(t, 0, 1.0, dur=0.6)
    tela.texto((C.LARGURA // 2, 1075), "Lucyana Figueira", fonte(62), C.DOURADO_CLARO, d, "ma")
    tela.texto((C.LARGURA // 2, 1155), "Conselheira Contábil | Contadora | Tributarista", fonte(32, False), C.BRANCO, d, "ma", caixa_max=(X0, 0, X1, 1920))
    if ctx.projeto.get("mostrar_whatsapp", True):
        e = rev(t, 0, 1.3, dur=0.6)
        pw = 640
        tela.caixa_arred((C.LARGURA // 2 - pw // 2, 1195, C.LARGURA // 2 + pw // 2, 1275), 40, fill=C.DOURADO + (int(255 * e),))
        tela.texto((C.LARGURA // 2, 1235), "WhatsApp " + C.MARCA["whatsapp"], fonte(40), C.AZUL, e, "mm", caixa_max=(X0, 0, X1, 1920))


CENAS = {"gancho": gancho, "texto": texto, "numero": numero, "lista": lista, "tabela": tabela,
         "grafico": grafico, "linha_tempo": linha_tempo, "comparativo": comparativo, "foto": foto,
         "fonte": fonte_, "cta": cta}


def desenhar(tela: Tela, cena: dict, t: float, dur: float, ctx):
    CENAS[cena["tipo"]](tela, cena, max(t, 0.0), dur, ctx)
