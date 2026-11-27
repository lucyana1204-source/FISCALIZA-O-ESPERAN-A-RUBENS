"""Revisão automática: rigor do roteiro, problemas visuais, textos cortados, sincronia e arquivo final."""
from __future__ import annotations
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageStat

from . import config as C
from . import roteiro as R
from . import voz as V

PLACEHOLDER = re.compile(r"\[[^\]]{0,120}\]")
DATA_BR = re.compile(r"^\d{2}/\d{2}/\d{4}$")


def _item(nivel, area, msg, cena=None):
    return {"nivel": nivel, "area": area, "msg": msg, "cena": cena}


def revisar_roteiro(p: dict) -> list[dict]:
    r = []
    cenas = p["cenas"]
    if len(cenas) < 2:
        r.append(_item("bloqueio", "roteiro", "O roteiro precisa de pelo menos 2 cenas."))
    if cenas and cenas[0]["tipo"] != "gancho":
        r.append(_item("aviso", "roteiro", "A primeira cena não é um gancho de atenção. Os 3 primeiros segundos decidem a retenção."))
    if cenas and cenas[-1]["tipo"] != "cta":
        r.append(_item("aviso", "roteiro", "A última cena não é um encerramento (CTA/assinatura)."))
    for i, c in enumerate(cenas, 1):
        blob = json.dumps(c, ensure_ascii=False)
        m = PLACEHOLDER.findall(c.get("narracao", "") + " " + c.get("titulo", "") + " " + blob)
        marc = [x for x in m if re.search(r"PREENCHER|CONFIRMAR|XXX|TODO|INSERIR", x, re.I)]
        if marc:
            r.append(_item("bloqueio", "pendência", f"Trecho a preencher ainda no texto: {marc[0][:60]}", i))
        if not c.get("narracao", "").strip():
            r.append(_item("aviso", "roteiro", "Cena sem narração (ficará ~2,5 s em silêncio).", i))
        if c["tipo"] == "gancho" and len(c.get("titulo", "")) > 90:
            r.append(_item("aviso", "visual", "Gancho muito longo; a letra ficará pequena.", i))
    # fontes e rigor técnico
    fontes = p.get("fontes", [])
    if R.tem_afirmacao_legal(p) and not fontes:
        r.append(_item("bloqueio", "rigor", "O roteiro trata de tributo/norma/prazo, mas nenhuma fonte oficial foi cadastrada."))
    for f in fontes:
        nome = f.get("norma") or "(sem nome)"
        cons = (f.get("consulta") or "").strip()
        if not DATA_BR.match(cons):
            r.append(_item("bloqueio", "rigor", f"Fonte '{nome}': informe a data de consulta (dd/mm/aaaa) depois de conferir a norma no site oficial."))
        else:
            try:
                d = datetime.strptime(cons, "%d/%m/%Y")
                if d > datetime.now():
                    r.append(_item("bloqueio", "rigor", f"Fonte '{nome}': data de consulta no futuro."))
                elif (datetime.now() - d).days > 60:
                    r.append(_item("aviso", "rigor", f"Fonte '{nome}': consulta há mais de 60 dias. Reconfirme a vigência."))
            except ValueError:
                r.append(_item("bloqueio", "rigor", f"Fonte '{nome}': data de consulta inválida."))
        if not f.get("url"):
            r.append(_item("aviso", "rigor", f"Fonte '{nome}' sem link oficial."))
    # normas citadas na narração sem fonte correspondente
    todas = " ".join(f.get("norma", "") + " " + f.get("descricao", "") for f in fontes)
    for it in R.checklist(p):
        if it["tipo"] == "Norma":
            num = re.search(r"\d[\d.]*(?:/\d{2,4})?", it["trecho"])
            if num and num.group(0).split("/")[0] not in todas:
                r.append(_item("aviso", "rigor", f"Norma citada ('{it['trecho']}') não consta na lista de fontes.", it["cena"]))
    # duração
    palavras = len(re.findall(r"\w+", " ".join(c.get("narracao", "") for c in cenas)))
    estimada = palavras / 2.7 + 0.95 * len(cenas) + 0.8
    alvo = p["duracao"]
    if estimada > alvo * 1.18:
        r.append(_item("aviso", "duração", f"Roteiro com {palavras} palavras deve passar de {alvo}s (estimativa {estimada:.0f}s). A voz será acelerada ou o vídeo ficará mais longo. Corte texto ou escolha duração maior."))
    elif estimada < alvo * 0.6:
        r.append(_item("aviso", "duração", f"Roteiro curto para {alvo}s (estimativa {estimada:.0f}s)."))
    # recursos
    if not any(C.PASTA_LOGO.glob("*.*")):
        r.append(_item("aviso", "marca", "Logotipo oficial não carregado (aba Marca). O vídeo usa um texto provisório no lugar."))
    if any(c["tipo"] == "foto" for c in cenas) and not any(C.PASTA_FOTOS.glob("*.*")):
        r.append(_item("aviso", "marca", "Cena de foto sem fotografia carregada (aba Marca). Aparece o monograma LF."))
    usando = [str(i) for i, c in enumerate(cenas, 1) if c.get("audio_proprio")]
    if usando:
        r.append(_item("aviso", "voz", "Cenas com a sua voz: " + ", ".join(usando) + ". A legenda segue o texto da narração; mantenha o texto igual ao que você falou."))
    motor = V.motor_disponivel()
    if motor == "espeak":
        r.append(_item("aviso", "voz", "Voz de teste (espeak-ng). Rode o instalador para baixar a voz feminina neural (Kokoro)."))
    elif motor == "nenhum":
        r.append(_item("bloqueio", "voz", "Nenhum motor de voz disponível. Rode o instalador."))
    return r


def revisar_layout(p: dict, lt: dict) -> list[dict]:
    """Executa um desenho de teste de cada cena no ponto em que todos os elementos já apareceram."""
    from . import render as RD
    ctx = RD.Contexto(p, lt)
    ctx.grupos = RD.preparar_legendas(lt)
    r = []
    W = C.LARGURA
    for i, (c, ct) in enumerate(zip(p["cenas"], lt["cenas"]), 1):
        reg, avisos = [], []
        RD.quadro(ctx, ct["t0"] + max(ct["dur"] - 0.05, 0.5), reg, avisos)
        for cid, a in avisos:
            if cid == c["id"]:
                r.append(_item("bloqueio", "visual", a, i))
        for b in reg:
            if b["cena"] not in (c["id"],):
                continue
            x0, y0, x1, y1 = b["caixa"]
            if x0 < C.MARGEM - 6 or x1 > W - C.MARGEM + 6:
                r.append(_item("bloqueio", "visual", f"Texto cortado/fora da margem segura: “{b['texto']}”", i))
            if y1 > 1290 and c["tipo"] not in ("cta",):
                r.append(_item("aviso", "visual", f"Texto invade a área da legenda: “{b['texto']}”", i))
            lim = b.get("limite")
            if lim and (x0 < lim[0] - 4 or x1 > lim[2] + 4) and lim[2] - lim[0] < W:
                r.append(_item("bloqueio", "visual", f"Texto excede a caixa: “{b['texto']}”", i))
    # legendas: largura segura
    for g in RD.preparar_legendas(lt):
        pass
    return r


def revisar_sincronia(p: dict, lt: dict) -> list[dict]:
    r = []
    for i, (c, ct) in enumerate(zip(p["cenas"], lt["cenas"]), 1):
        ws = ct["palavras"]
        fim_cena = ct["t0"] + ct["dur"]
        if ws:
            if any(b["t0"] < a["t0"] - 1e-6 or b["t0"] < a["t1"] - 0.05 for a, b in zip(ws, ws[1:])):
                r.append(_item("bloqueio", "sincronia", "Palavras da legenda fora de ordem.", i))
            if ws[-1]["t1"] > fim_cena - 0.15:
                r.append(_item("bloqueio", "sincronia", "A fala termina junto com o fim da cena (sem respiro).", i))
            if ws[0]["t0"] < ct["t0"]:
                r.append(_item("bloqueio", "sincronia", "Legenda começa antes da cena.", i))
        if ct["dur"] < 1.5:
            r.append(_item("aviso", "ritmo", f"Cena muito curta ({ct['dur']:.1f}s).", i))
        if ct["dur"] > 20:
            r.append(_item("aviso", "ritmo", f"Cena longa ({ct['dur']:.0f}s): a retenção cai. Divida em duas.", i))
    for i, ct in enumerate(lt["cenas"], 1):
        if ct.get("voz_propria") and ct["palavras"]:
            if not (1.2 <= ct["ritmo_pal_s"] <= 4.6):
                r.append(_item("aviso", "sincronia", f"Áudio próprio com ritmo incomum ({ct['ritmo_pal_s']} palavras/s). Confira se o texto da cena é o mesmo que você falou; a legenda segue o texto.", i))
    if lt["fator_velocidade"] > 1.03:
        r.append(_item("aviso", "ritmo", f"A fala precisou ser acelerada {lt['fator_velocidade']:.2f}× para caber em {lt['alvo']:.0f}s e ficará menos natural. Reduza o texto."))
    tol = max(2.0, lt["alvo"] * 0.08)
    if lt["total"] > lt["alvo"] + tol:
        r.append(_item("bloqueio", "duração", f"Vídeo de {lt['total']:.1f}s excede os {lt['alvo']:.0f}s escolhidos. Corte texto ou escolha duração maior."))
    elif lt["total"] < lt["alvo"] - max(3.0, lt["alvo"] * 0.2):
        r.append(_item("aviso", "duração", f"Vídeo de {lt['total']:.1f}s, abaixo dos {lt['alvo']:.0f}s escolhidos."))
    return r


def _ffprobe(arq: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(arq)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def revisar_arquivo(arq: Path, lt: dict, pasta: Path) -> list[dict]:
    r = []
    info = _ffprobe(arq)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not v or (v["width"], v["height"]) != (C.LARGURA, C.ALTURA):
        r.append(_item("bloqueio", "arquivo", f"Resolução incorreta: {v and (v['width'], v['height'])}"))
    if v and v["codec_name"] != "h264":
        r.append(_item("bloqueio", "arquivo", f"Codec de vídeo {v['codec_name']} (esperado h264)."))
    if v and eval(v["r_frame_rate"]) != C.FPS:
        r.append(_item("aviso", "arquivo", f"Taxa de quadros {v['r_frame_rate']}."))
    if not a:
        r.append(_item("bloqueio", "arquivo", "MP4 sem faixa de áudio."))
    else:
        dv, da = float(v["duration"]), float(a["duration"])
        if abs(dv - da) > 0.15:
            r.append(_item("bloqueio", "sincronia", f"Áudio ({da:.2f}s) e vídeo ({dv:.2f}s) com durações diferentes."))
    # amostragem de quadros: preto/vazio e contato
    quadros = []
    for k, ct in enumerate(lt["cenas"]):
        t = ct["t0"] + min(ct["dur"] * 0.7, ct["dur"] - 0.1)
        png = pasta / f"_q{k}.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(arq), "-frames:v", "1", str(png)], check=True)
        im = Image.open(png).convert("RGB")
        st = ImageStat.Stat(im.convert("L"))
        if st.mean[0] < 12 or st.stddev[0] < 6:
            r.append(_item("bloqueio", "visual", f"Quadro em {t:.1f}s praticamente vazio/preto.", k + 1))
        quadros.append(im.resize((270, 480)))
        png.unlink(missing_ok=True)
    folha = Image.new("RGB", (270 * min(len(quadros), 6), 480 * ((len(quadros) + 5) // 6)), C.AZUL)
    for k, q in enumerate(quadros):
        folha.paste(q, ((k % 6) * 270, (k // 6) * 480))
    folha.save(pasta / "contato.png")
    return r


def revisar(p: dict, lt: dict | None = None, arquivo: Path | None = None, pasta: Path | None = None) -> dict:
    itens = revisar_roteiro(p)
    if lt:
        itens += revisar_layout(p, lt)
        itens += revisar_sincronia(p, lt)
    if lt and arquivo and arquivo.exists():
        itens += revisar_arquivo(arquivo, lt, pasta or arquivo.parent)
    return {
        "bloqueios": [i for i in itens if i["nivel"] == "bloqueio"],
        "avisos": [i for i in itens if i["nivel"] == "aviso"],
        "checklist": R.checklist(p),
        "gerado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
    }
