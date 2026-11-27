"""Utilitários: fontes, easing, quebra de texto e contexto de desenho com registro de caixas."""
from __future__ import annotations
import math
import os
import platform
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from . import config as C

_CAND_REG = [
    "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",
    "/Library/Fonts/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
_CAND_BOLD = [
    "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def _achar(lista):
    for p in lista:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("Nenhuma fonte Arial/Liberation encontrada. Instale a fonte Arial.")


@lru_cache(maxsize=None)
def caminho_fonte(negrito: bool) -> str:
    return _achar(_CAND_BOLD if negrito else _CAND_REG)


@lru_cache(maxsize=512)
def fonte(tam: int, negrito: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(caminho_fonte(negrito), int(tam))


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x ** 3


def ease_back(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def prog(t, inicio, dur):
    """Progresso 0..1 de uma animação que começa em `inicio` e dura `dur`."""
    return clamp((t - inicio) / max(dur, 1e-6))


def lerp(a, b, x):
    return a + (b - a) * x


def cor_alfa(cor, a):
    return (cor[0], cor[1], cor[2], int(clamp(a) * 255))


# ---------- texto ----------
def medir(texto, f):
    b = f.getbbox(texto)
    return b[2] - b[0], b[3] - b[1]


def quebrar(texto: str, f, largura: int) -> list[str]:
    linhas: list[str] = []
    for par in str(texto).split("\n"):
        atual = ""
        for pal in par.split():
            teste = (atual + " " + pal).strip()
            if f.getlength(teste) <= largura or not atual:
                atual = teste
            else:
                linhas.append(atual)
                atual = pal
        linhas.append(atual)
    return linhas


def ajustar(texto: str, largura: int, altura: int, tam_max: int, tam_min: int = 28,
            negrito: bool = True, entrelinha: float = 1.18):
    """Escolhe o maior corpo de letra que cabe na caixa. Retorna (fonte, linhas, cabeu)."""
    tam = tam_max
    while tam >= tam_min:
        f = fonte(tam, negrito)
        linhas = quebrar(texto, f, largura)
        h = int(len(linhas) * tam * entrelinha)
        if h <= altura and all(f.getlength(l) <= largura for l in linhas):
            return f, linhas, True
        tam -= 2
    f = fonte(tam_min, negrito)
    return f, quebrar(texto, f, largura), False


class Tela:
    """Superfície de desenho (RGB) com blend RGBA e registro de caixas de texto para a revisão."""

    def __init__(self, img: Image.Image, registro: list | None = None, cena_id: str = ""):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")
        self.registro = registro
        self.cena_id = cena_id
        self.avisos: list[str] = []

    @property
    def L(self):
        return self.img.width

    def aviso(self, msg):
        if msg not in self.avisos:
            self.avisos.append(msg)

    def texto(self, xy, txt, f, cor=C.BRANCO, alfa=1.0, ancora="la", sombra=False, caixa_max=None):
        if alfa <= 0.01 or not txt:
            return
        x, y = xy
        if sombra:
            self.d.text((x + 3, y + 4), txt, font=f, fill=(0, 0, 0, int(110 * alfa)), anchor=ancora)
        self.d.text((x, y), txt, font=f, fill=cor_alfa(cor[:3], alfa * (cor[3] / 255 if len(cor) > 3 else 1)), anchor=ancora)
        if self.registro is not None:
            bb = self.d.textbbox((x, y), txt, font=f, anchor=ancora)
            self.registro.append({"cena": self.cena_id, "texto": txt[:40], "caixa": bb,
                                  "limite": caixa_max})

    def bloco(self, x, y, linhas, f, cor=C.BRANCO, alfa=1.0, alinhar="left", largura=0,
              entrelinha=1.18, sombra=False, caixa_max=None):
        """Desenha várias linhas. Retorna y final."""
        lh = int(f.size * entrelinha)
        for i, l in enumerate(linhas):
            if alinhar == "center":
                self.texto((x + largura / 2, y + i * lh), l, f, cor, alfa, "ma", sombra, caixa_max)
            elif alinhar == "right":
                self.texto((x + largura, y + i * lh), l, f, cor, alfa, "ra", sombra, caixa_max)
            else:
                self.texto((x, y + i * lh), l, f, cor, alfa, "la", sombra, caixa_max)
        return y + len(linhas) * lh

    def caixa_arred(self, caixa, raio, fill=None, outline=None, largura=2):
        self.d.rounded_rectangle(caixa, radius=raio, fill=fill, outline=outline, width=largura)

    def texto_ajustado(self, caixa, txt, tam_max, tam_min=30, cor=C.BRANCO, alfa=1.0,
                       alinhar="center", negrito=True, sombra=False, valign="top", entrelinha=1.18):
        x0, y0, x1, y1 = caixa
        f, linhas, ok = ajustar(txt, x1 - x0, y1 - y0, tam_max, tam_min, negrito, entrelinha)
        if not ok:
            self.aviso(f"Texto não cabe na caixa ({txt[:40]}…): reduza o texto.")
        h = int(len(linhas) * f.size * entrelinha)
        y = y0 + ((y1 - y0 - h) // 2 if valign == "middle" else 0)
        self.bloco(x0, y, linhas, f, cor, alfa, alinhar, x1 - x0, entrelinha, sombra, caixa_max=caixa)
        return y + h
