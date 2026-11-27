"""Ícones vetoriais desenhados por código (sem arquivos externos, sem licença de terceiros)."""
from __future__ import annotations
import math
from functools import lru_cache
from PIL import Image, ImageDraw
from . import config as C

SS = 4  # supersampling para suavizar bordas
NOMES = ["check", "alerta", "calendario", "documento", "moeda", "balanca", "escudo", "engrenagem",
         "relogio", "grafico", "pessoa", "predio", "lupa", "seta", "lampada", "cadeado", "estrela"]


def _p(d, s, cor):
    """Retorna funções utilitárias em coordenadas 0..100."""
    k = s / 100.0
    return k, (lambda *v: [x * k for x in v])


@lru_cache(maxsize=256)
def icone(nome: str, tam: int, cor=C.DOURADO) -> Image.Image:
    s = tam * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = s / 100.0
    w = max(2, int(7 * k))
    c = tuple(cor[:3]) + (255,)

    def P(*v):
        return [x * k for x in v]

    if nome == "check":
        d.line(P(20, 52, 42, 74, 82, 26), fill=c, width=int(11 * k), joint="curve")
    elif nome == "alerta":
        d.polygon(P(50, 10, 92, 85, 8, 85), outline=c, width=w)
        d.line(P(50, 38, 50, 62), fill=c, width=w)
        d.ellipse(P(46, 70, 54, 78), fill=c)
    elif nome == "calendario":
        d.rounded_rectangle(P(12, 20, 88, 88), radius=8 * k, outline=c, width=w)
        d.line(P(12, 40, 88, 40), fill=c, width=w)
        d.line(P(32, 10, 32, 28), fill=c, width=w)
        d.line(P(68, 10, 68, 28), fill=c, width=w)
        for i in range(3):
            for j in range(2):
                d.rectangle(P(24 + i * 20, 50 + j * 17, 34 + i * 20, 60 + j * 17), fill=c)
    elif nome == "documento":
        d.polygon(P(22, 8, 62, 8, 80, 26, 80, 92, 22, 92), outline=c, width=w)
        d.line(P(62, 8, 62, 26, 80, 26), fill=c, width=w)
        for y in (42, 56, 70):
            d.line(P(32, y, 70, y), fill=c, width=int(5 * k))
    elif nome == "moeda":
        d.ellipse(P(8, 8, 92, 92), outline=c, width=w)
        d.arc(P(32, 24, 68, 52), 140, 400, fill=c, width=int(6 * k))
        d.arc(P(32, 48, 68, 76), 320, 580, fill=c, width=int(6 * k))
        d.line(P(50, 18, 50, 82), fill=c, width=int(5 * k))
    elif nome == "balanca":
        d.line(P(50, 14, 50, 86), fill=c, width=w)
        d.line(P(26, 86, 74, 86), fill=c, width=w)
        d.line(P(16, 28, 84, 28), fill=c, width=w)
        for cx in (22, 78):
            d.line(P(cx, 28, cx - 12, 58), fill=c, width=int(4 * k))
            d.line(P(cx, 28, cx + 12, 58), fill=c, width=int(4 * k))
            d.arc(P(cx - 14, 46, cx + 14, 72), 0, 180, fill=c, width=w)
    elif nome == "escudo":
        d.polygon(P(50, 8, 88, 22, 84, 60, 50, 92, 16, 60, 12, 22), outline=c, width=w)
        d.line(P(32, 50, 46, 64, 70, 36), fill=c, width=int(8 * k), joint="curve")
    elif nome == "engrenagem":
        d.ellipse(P(26, 26, 74, 74), outline=c, width=w)
        d.ellipse(P(40, 40, 60, 60), outline=c, width=int(5 * k))
        for a in range(0, 360, 45):
            x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line(P(50 + 24 * x, 50 + 24 * y, 50 + 40 * x, 50 + 40 * y), fill=c, width=int(10 * k))
    elif nome == "relogio":
        d.ellipse(P(8, 8, 92, 92), outline=c, width=w)
        d.line(P(50, 50, 50, 24), fill=c, width=w)
        d.line(P(50, 50, 70, 60), fill=c, width=w)
    elif nome == "grafico":
        d.line(P(12, 10, 12, 88, 92, 88), fill=c, width=w)
        for i, h in enumerate((30, 48, 66)):
            x = 26 + i * 22
            d.rectangle(P(x, 88 - h, x + 14, 88), fill=c)
    elif nome == "pessoa":
        d.ellipse(P(34, 10, 66, 42), outline=c, width=w)
        d.arc(P(14, 48, 86, 120), 180, 360, fill=c, width=w)
    elif nome == "predio":
        d.rectangle(P(22, 12, 78, 90), outline=c, width=w)
        for i in range(3):
            for j in range(4):
                d.rectangle(P(32 + i * 16, 22 + j * 16, 38 + i * 16, 30 + j * 16), fill=c)
    elif nome == "lupa":
        d.ellipse(P(10, 10, 62, 62), outline=c, width=w)
        d.line(P(54, 54, 88, 88), fill=c, width=int(10 * k))
    elif nome == "seta":
        d.line(P(14, 50, 82, 50), fill=c, width=w)
        d.line(P(58, 24, 84, 50, 58, 76), fill=c, width=w, joint="curve")
    elif nome == "lampada":
        d.ellipse(P(24, 8, 76, 60), outline=c, width=w)
        d.line(P(38, 74, 62, 74), fill=c, width=w)
        d.line(P(42, 86, 58, 86), fill=c, width=w)
        d.line(P(36, 60, 36, 74), fill=c, width=int(5 * k))
        d.line(P(64, 60, 64, 74), fill=c, width=int(5 * k))
    elif nome == "cadeado":
        d.rounded_rectangle(P(18, 42, 82, 90), radius=8 * k, outline=c, width=w)
        d.arc(P(30, 10, 70, 70), 180, 360, fill=c, width=w)
        d.ellipse(P(44, 58, 56, 70), fill=c)
    else:  # estrela (padrão)
        pts = []
        for i in range(10):
            r = 44 if i % 2 == 0 else 19
            a = math.radians(-90 + i * 36)
            pts.append((50 + r * math.cos(a), 50 + r * math.sin(a)))
        d.polygon([(x * k, y * k) for x, y in pts], outline=c, width=w)
    return im.resize((tam, tam), Image.LANCZOS)


def colar(img: Image.Image, nome: str, xy, tam: int, cor=C.DOURADO, alfa: float = 1.0):
    ic = icone(nome if nome in NOMES else "estrela", tam, tuple(cor[:3]))
    if alfa < 1.0:
        ic = ic.copy()
        a = ic.getchannel("A").point(lambda v: int(v * alfa))
        ic.putalpha(a)
    img.paste(ic, (int(xy[0]), int(xy[1])), ic)
