"""Linha do tempo, quadros, transições, legendas dinâmicas e exportação MP4 1080x1920 (FFmpeg)."""
from __future__ import annotations
import json
import math
import multiprocessing as mp
import os
import re
import subprocess
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import config as C
from . import cenas as CE
from . import audio as AU
from . import voz as V
from .util import Tela, fonte, ajustar, ease_out, ease_in_out, prog, lerp, clamp, cor_alfa

PRE, POS, TRANS = 0.40, 0.55, 0.45
RITMO_BASE = 0.92  # fala levemente mais lenta que o padrão do motor de voz
ACEL_MAX = 1.08
TIPOS_TRANS = ["deslizar", "fade", "cortina", "zoom"]


# ====================================================================== linha do tempo (áudio + tempos)
def construir_linha_tempo(p: dict, pasta: Path, progresso=lambda *_: None) -> dict:
    """Sintetiza a narração por cena, ajusta ao tempo escolhido e calcula tempos de cenas e palavras."""
    pasta.mkdir(parents=True, exist_ok=True)
    alvo = float(p["duracao"])
    vel = RITMO_BASE * float(p.get("voz", {}).get("velocidade", 1.0))
    brutos = []
    for i, c in enumerate(p["cenas"]):
        progresso("voz", i / max(len(p["cenas"]), 1), f"Narrando cena {i + 1}/{len(p['cenas'])}")
        texto = (c.get("narracao") or "").strip()
        proprio = None
        if c.get("audio_proprio"):
            arq = pasta / "audio_proprio" / Path(c["audio_proprio"]).name
            if arq.exists():
                proprio = arq
        if not texto and not proprio:
            brutos.append(None)
            continue
        if proprio:
            r = V.preparar_audio_proprio(proprio, pasta)
        else:
            r = V.sintetizar(texto, pasta / "voz.wav", vel)
        a, sr = V._ler_wav(r["wav"])
        ini, fim, _ = V.limites_fala(a, sr)
        brutos.append({"r": r, "a": a, "sr": sr, "ini": max(0.0, ini - 0.04), "fim": min(len(a) / sr, fim + 0.10),
                       "texto": texto, "proprio": bool(proprio)})

    def total(f=1.0):
        t = 0.0
        for b in brutos:
            fala = ((b["fim"] - b["ini"]) / (1.0 if b["proprio"] else f)) if b else 2.5
            t += PRE + fala + POS
        return t + 0.8  # sobra na última cena

    fator = 1.0
    t0 = total()
    if t0 > alvo:
        sem_fala = sum(PRE + POS for _ in brutos) + 0.8
        fala_tot = sum((b["fim"] - b["ini"]) for b in brutos if b and not b["proprio"])
        fixo = sum((b["fim"] - b["ini"]) for b in brutos if b and b["proprio"])
        folga = max(alvo - sem_fala - fixo, 1.0)
        fator = min(max(fala_tot / folga, 1.0), ACEL_MAX)
    cenas_t = []
    pos_acum = 0.0
    extra = max(0.0, alvo - total(fator))
    por_cena = min(extra / max(len(brutos), 1), 1.6)
    pedacos = []
    for i, (c, b) in enumerate(zip(p["cenas"], brutos)):
        ult = i == len(brutos) - 1
        if b:
            seg = b["a"][int(b["ini"] * b["sr"]): int(b["fim"] * b["sr"])]
            if fator > 1.001 and not b["proprio"]:
                seg = _atempo(seg, b["sr"], fator, pasta)
            fala = len(seg) / b["sr"]
            ap = np.concatenate([np.zeros(int(0.02 * b["sr"]), dtype=np.float32), seg])
            palavras = V.tempos_palavras(b["texto"], seg, b["sr"]) if b["texto"] else []
        else:
            seg, fala, palavras, ap = np.zeros(0, dtype=np.float32), 2.5, [], np.zeros(0, dtype=np.float32)
        pre = PRE if i else 0.3
        pos = POS + por_cena + (0.8 if ult else 0.0)
        dur = pre + fala + pos
        cenas_t.append({
            "t0": pos_acum, "dur": dur, "pre": pre, "fala": fala,
            "voz_propria": bool(b and b["proprio"]), "ritmo_pal_s": round(len(palavras) / fala, 2) if fala else 0,
            "palavras": [{"w": w["w"], "t0": pos_acum + pre + w["t0"], "t1": pos_acum + pre + w["t1"]} for w in palavras],
        })
        pedacos.append((pos_acum + pre, seg))
        pos_acum += dur
    total_s = pos_acum
    trilha = np.zeros(int((total_s + 0.5) * AU.SR), dtype=np.float32)
    for inicio, seg in pedacos:
        i0 = int(inicio * AU.SR)
        if len(seg):
            trilha[i0:i0 + len(seg)] += seg[: len(trilha) - i0]
    trans = [ct["t0"] for ct in cenas_t[1:]]
    musica = next(iter(sorted(C.PASTA_MUSICA.glob("*.mp3")) + sorted(C.PASTA_MUSICA.glob("*.wav"))), None)
    mix = AU.mixar(trilha, total_s, trans, bool(p.get("usar_musica", True)), musica)
    wav = pasta / "audio_final.wav"
    AU.salvar_wav(mix, wav)
    lt = {"cenas": cenas_t, "total": total_s, "alvo": alvo, "fator_velocidade": fator,
          "motor_voz": ("voz própria + " if any(b and b["proprio"] for b in brutos) else "") + next((b["r"]["motor"] for b in brutos if b and not b["proprio"]), ""), "audio": str(wav)}
    (pasta / "linha_tempo.json").write_text(json.dumps(lt, ensure_ascii=False, indent=1), encoding="utf-8")
    return lt


def _atempo(seg, sr, fator, pasta):
    tmp_in, tmp_out = pasta / "_t_in.wav", pasta / "_t_out.wav"
    AU_sr = sr
    import wave
    with wave.open(str(tmp_in), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_in), "-filter:a", f"atempo={fator:.4f}", str(tmp_out)], check=True)
    r, _ = V._ler_wav(tmp_out)
    tmp_in.unlink(missing_ok=True); tmp_out.unlink(missing_ok=True)
    return r


# ====================================================================== contexto de renderização
class Contexto:
    def __init__(self, projeto: dict, lt: dict, prévia=False):
        self.projeto, self.lt, self.previa = projeto, lt, prévia
        self._logo = None
        self._logo_ok = False
        self._fotos = {}
        self._bg = None
        self._glow = None
        self._masc = {}
        self.registro: list | None = None

    # ---- logotipo oficial estendido (carregado pela usuária) ----
    def logo_arq(self):
        for ext in ("png", "webp", "jpg", "jpeg"):
            for f in sorted(C.PASTA_LOGO.glob(f"*.{ext}")):
                return f
        return None

    def _carregar_logo(self):
        if not self._logo_ok:
            f = self.logo_arq()
            self._logo = Image.open(f).convert("RGBA") if f else None
            self._logo_ok = True
        return self._logo

    @lru_cache(maxsize=8)
    def logo_grande(self, mw, mh):
        lg = self._carregar_logo()
        if lg is None:
            return None
        r = min(mw / lg.width, mh / lg.height)
        return lg.resize((max(1, int(lg.width * r)), max(1, int(lg.height * r))), Image.LANCZOS)

    # ---- fotos: apenas redimensionamento proporcional e recorte, sem filtros ou deformação ----
    def foto(self, nome, w, h, zoom=1.0):
        arq = None
        if nome and (C.PASTA_FOTOS / nome).exists():
            arq = C.PASTA_FOTOS / nome
        else:
            fs = [f for e in ("png", "jpg", "jpeg", "webp") for f in sorted(C.PASTA_FOTOS.glob(f"*.{e}"))]
            arq = fs[0] if fs else None
        if arq is None:
            return None
        if arq not in self._fotos:
            im = Image.open(arq)
            from PIL import ImageOps
            self._fotos[arq] = ImageOps.exif_transpose(im).convert("RGB")
        im = self._fotos[arq]
        escala = max(w / im.width, h / im.height)  # mesma escala nos dois eixos => sem distorção
        cw, ch = w / escala / zoom, h / escala / zoom
        cx = im.width / 2
        topo = max(0.0, min((im.height - ch) * 0.22, im.height - ch))  # mantém o rosto no enquadramento
        box = (cx - cw / 2, topo, cx + cw / 2, topo + ch)
        return im.resize((w, h), Image.LANCZOS, box=box)

    def mascara(self, w, h, r):
        k = (w, h, r)
        if k not in self._masc:
            s = 3
            m = Image.new("L", (w * s, h * s), 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, w * s - 1, h * s - 1), r * s, fill=255)
            self._masc[k] = m.resize((w, h), Image.LANCZOS)
        return self._masc[k]

    # ---- fundo animado ----
    def fundo(self, t):
        if self._bg is None:
            W, H = C.LARGURA, C.ALTURA
            a = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
            top, bot = np.array(C.AZUL_2, np.float32), np.array(C.AZUL, np.float32)
            g = top * (1 - a) + bot * a
            g = np.repeat(g, W, axis=1)
            img = Image.fromarray(g.astype(np.uint8), "RGB")
            d = ImageDraw.Draw(img, "RGBA")
            for y in range(0, H, 96):
                d.line((0, y, W, y), fill=(255, 255, 255, 5), width=1)
            d.rectangle((0, 0, W, 10), fill=C.DOURADO + (255,))
            d.rectangle((0, H - 10, W, H), fill=C.DOURADO + (255,))
            d.line((C.MARGEM - 24, 280, C.MARGEM - 24, 1210), fill=C.DOURADO + (60,), width=2)
            self._bg = img
            gl = Image.new("L", (900, 900), 0)
            ImageDraw.Draw(gl).ellipse((300, 300, 600, 600), fill=60)
            self._glow = gl.filter(ImageFilter.GaussianBlur(95))
        img = self._bg.copy()
        for k, (cx, cy, vx, vy) in enumerate(((200, 500, 0.9, 0.7), (850, 1250, 0.7, 1.1), (500, 1700, 1.2, 0.6))):
            x = int(cx + 170 * math.sin(t * 0.35 * vx + k)) - 450
            y = int(cy + 140 * math.cos(t * 0.3 * vy + k * 2)) - 450
            img.paste(Image.new("RGB", self._glow.size, C.DOURADO), (x, y), self._glow)
        return img


# ====================================================================== transições
def transicao(tipo: str, A: Image.Image, B: Image.Image, e: float) -> Image.Image:
    W, H = A.size
    e = ease_in_out(e)
    if tipo == "fade":
        return Image.blend(A, B, e)
    if tipo == "deslizar":
        out = A.copy()
        dx = int(W * 0.30 * e)
        out.paste(A.crop((dx, 0, W, H)), (0, 0))
        out.paste(B, (int(W * (1 - e)), 0))
        d = ImageDraw.Draw(out)
        x = int(W * (1 - e))
        d.rectangle((x - 6, 0, x, H), fill=C.DOURADO)
        return out
    if tipo == "cortina":
        out = A.copy()
        y = int(H * (1 - e))
        out.paste(B.crop((0, y, W, H)), (0, y))
        ImageDraw.Draw(out).rectangle((0, y - 6, W, y + 2), fill=C.DOURADO)
        return out
    # zoom: A cresce e dissolve em B
    s = 1 + 0.18 * e
    cw, ch = W / s, H / s
    za = A.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    return Image.blend(za, B, e)


# ====================================================================== legendas e elementos fixos
def _agrupar(palavras: list[dict]) -> list[list[dict]]:
    grupos, atual = [], []
    for w in palavras:
        atual.append(w)
        n_ch = sum(len(x["w"]) + 1 for x in atual)
        if re.search(r"[.!?;:]$", w["w"]) or len(atual) >= 4 or n_ch >= 24:
            grupos.append(atual)
            atual = []
    if atual:
        grupos.append(atual)
    return grupos


def preparar_legendas(lt: dict):
    gr = []
    for ct in lt["cenas"]:
        gr += _agrupar(ct["palavras"])
    return gr


def desenhar_legenda(tela: Tela, grupos: list, t: float):
    ativo = None
    for i, g in enumerate(grupos):
        fim = grupos[i + 1][0]["t0"] if i + 1 < len(grupos) and grupos[i + 1][0]["t0"] - g[-1]["t1"] < 0.5 else g[-1]["t1"] + 0.12
        if g[0]["t0"] - 0.03 <= t < fim:
            ativo = g
            break
    if not ativo:
        return
    texto = " ".join(w["w"] for w in ativo)
    f, linhas, ok = ajustar(texto, C.LARGURA - 2 * C.MARGEM - 60, 220, 70, 46)
    # separa palavras em linhas
    idx = 0
    pos = []
    for l in linhas:
        n = len(l.split())
        pos.append(ativo[idx: idx + n])
        idx += n
    lh = int(f.size * 1.25)
    h = lh * len(pos)
    y0 = 1380 - h // 2
    larg = max(f.getlength(l) for l in linhas)
    tela.caixa_arred((C.LARGURA // 2 - larg / 2 - 34, y0 - 18, C.LARGURA // 2 + larg / 2 + 34, y0 + h + 10), 30, fill=C.AZUL + (165,))
    ent = ease_out(prog(t, ativo[0]["t0"] - 0.03, 0.12))
    for li, ws in enumerate(pos):
        if not ws:
            continue
        esp = f.getlength(" ")
        tot = sum(f.getlength(w["w"]) for w in ws) + esp * (len(ws) - 1)
        x = C.LARGURA / 2 - tot / 2
        for w in ws:
            atual = w["t0"] <= t < w["t1"] + 0.02
            cor = C.DOURADO_CLARO if atual else C.BRANCO
            tela.texto((x, y0 + li * lh + int((1 - ent) * 12)), w["w"], f, cor, 0.55 + 0.45 * ent if not atual else 1.0,
                       sombra=True, caixa_max=(0, 0, C.LARGURA, C.ALTURA))
            x += f.getlength(w["w"]) + esp


def desenhar_moldura(tela: Tela, ctx: Contexto, t: float, previa: bool):
    """Logo, marca-d'água LF, assinatura e aviso: presentes em todos os quadros."""
    logo = ctx.logo_grande(560, 110)
    if logo is not None:
        tela.img.paste(logo, (C.MARGEM, 120), logo)
    else:
        tela.texto((C.MARGEM, 125), "LUCYANA FIGUEIRA", fonte(46), C.DOURADO_CLARO, 1.0, "la", caixa_max=(0, 0, C.LARGURA, 400))
        tela.texto((C.MARGEM, 182), "Conselheira Contábil | Tributarista", fonte(28, False), C.BRANCO, 0.9, "la", caixa_max=(0, 0, C.LARGURA, 400))
    # marca-d'água LF
    cx, cy, r = C.LARGURA - C.MARGEM - 52, 172, 52
    tela.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=C.DOURADO + (150,), width=4)
    tela.texto((cx, cy), "LF", fonte(48), C.DOURADO, 0.62, "mm", caixa_max=(0, 0, C.LARGURA, 400))
    # assinatura e aviso
    tela.d.rectangle((C.MARGEM, 1618, C.LARGURA - C.MARGEM, 1620), fill=C.DOURADO + (120,))
    tela.texto((C.LARGURA // 2, 1640), "Lucyana Figueira", fonte(40), C.DOURADO_CLARO, 1.0, "ma", caixa_max=(0, 0, C.LARGURA, 1920))
    tela.texto((C.LARGURA // 2, 1692), "Conselheira Contábil | Contadora | Tributarista", fonte(29, False), C.BRANCO, 1.0, "ma", caixa_max=(0, 0, C.LARGURA, 1920))
    tela.texto((C.LARGURA // 2, 1752), C.MARCA["aviso"], fonte(24, False), C.CINZA, 1.0, "ma", caixa_max=(0, 0, C.LARGURA, 1920))
    if previa:
        tela.d.rectangle((0, 40, C.LARGURA, 96), fill=(160, 20, 20, 235))
        tela.texto((C.LARGURA // 2, 68), "PRÉVIA — NÃO APROVADO PARA PUBLICAÇÃO", fonte(34), C.BRANCO, 1.0, "mm", caixa_max=(0, 0, C.LARGURA, 400))
    # barra de progresso discreta
    total = ctx.lt["total"]
    tela.d.rectangle((0, C.ALTURA - 10, int(C.LARGURA * clamp(t / total)), C.ALTURA - 4), fill=C.DOURADO_CLARO + (255,))


# ====================================================================== quadro
def indice_cena(lt, t):
    for i, ct in enumerate(lt["cenas"]):
        if t < ct["t0"] + ct["dur"] or i == len(lt["cenas"]) - 1:
            return i
    return 0


def quadro(ctx: Contexto, t: float, registro: list | None = None, avisos: list | None = None) -> Image.Image:
    p, lt = ctx.projeto, ctx.lt
    i = indice_cena(lt, t)
    ct = lt["cenas"][i]
    local = t - ct["t0"]

    def cena_img(k, tl):
        c = p["cenas"][k]
        img = ctx.fundo(t)
        tela = Tela(img, registro, c["id"])
        CE.desenhar(tela, c, tl, lt["cenas"][k]["dur"], ctx)
        if avisos is not None:
            for a in tela.avisos:
                avisos.append((c["id"], a))
        return img

    B = cena_img(i, local)
    if i > 0 and local < TRANS:
        ant = lt["cenas"][i - 1]
        A = cena_img(i - 1, t - ant["t0"])
        B = transicao(TIPOS_TRANS[(i - 1) % len(TIPOS_TRANS)], A, B, local / TRANS)
    tela = Tela(B, registro, "moldura")
    desenhar_moldura(tela, ctx, t, ctx.previa)
    tela_leg = Tela(B, registro, "legenda")
    desenhar_legenda(tela_leg, ctx.grupos, t)
    return B


# ====================================================================== exportação
_G: dict = {}


def _init(projeto, lt, previa, tam):
    ctx = Contexto(projeto, lt, previa)
    ctx.grupos = preparar_legendas(lt)
    _G["ctx"], _G["tam"] = ctx, tam


def _worker(i):
    ctx = _G["ctx"]
    img = quadro(ctx, i / C.FPS)
    if _G["tam"] != (C.LARGURA, C.ALTURA):
        img = img.resize(_G["tam"], Image.BILINEAR)
    return img.tobytes()


def renderizar_video(p: dict, lt: dict, saida: Path, previa=False, escala=1.0, progresso=lambda *_: None,
                     procs: int | None = None) -> Path:
    n = int(math.ceil(lt["total"] * C.FPS))
    w, h = int(C.LARGURA * escala), int(C.ALTURA * escala)
    w, h = w - w % 2, h - h % 2
    procs = procs or max(1, min(os.cpu_count() or 2, 8))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
           "-r", str(C.FPS), "-i", "-", "-i", lt["audio"], "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "veryfast" if previa else "medium", "-crf", "28" if previa else "17",
           "-profile:v", "high", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-t", f"{n / C.FPS:.3f}", str(saida)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    ctxmp = mp.get_context("fork" if os.name != "nt" else "spawn")
    try:
        with ctxmp.Pool(procs, initializer=_init, initargs=(p, lt, previa, (w, h))) as pool:
            for k, raw in enumerate(pool.imap(_worker, range(n), chunksize=4)):
                proc.stdin.write(raw)
                if k % 15 == 0:
                    eta = (time.time() - t0) / (k + 1) * (n - k - 1)
                    progresso("video", k / n, f"Renderizando quadro {k}/{n} (faltam ~{int(eta)}s)")
        proc.stdin.close()
    except BaseException:
        proc.kill()
        raise
    if proc.wait() != 0:
        raise RuntimeError("FFmpeg falhou ao gerar o MP4.")
    progresso("video", 1.0, "Vídeo concluído")
    return saida
