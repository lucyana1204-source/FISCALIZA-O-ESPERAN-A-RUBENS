"""Narração feminina em português do Brasil, 100% local.

Ordem de preferência (a narração precisa ser FEMININA em pt-BR):
  1. Kokoro-82M, voz pf_dora (neural, offline, licença Apache-2.0)
  2. Microsoft Maria (SAPI do Windows, offline)
  3. Piper (offline; as vozes pt-BR oficiais do Piper são masculinas: use só se tiver um modelo feminino)
  4. espeak-ng (somente teste/desenvolvimento, voz robótica)
Também calcula o tempo de cada palavra para a legenda.
"""
from __future__ import annotations
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

from . import config as C

SR_PADRAO = 44100
_PIPER_CACHE: dict = {}

# Pronúncia de siglas e termos (editável pela usuária em voz/pronuncias.json)
PRONUNCIAS = {
    "CBS": "cê bê esse", "IBS": "i bê esse", "IS": "Imposto Seletivo", "ICMS": "i cê eme esse",
    "ISS": "i esse esse", "IPI": "i pê i", "PIS": "pis", "COFINS": "cofins", "Cofins": "cofins",
    "CNPJ": "cê ene pê jota", "CPF": "cê pê efe", "IRPF": "i érre pê efe", "IRPJ": "i érre pê jota",
    "CSLL": "cê esse ele ele", "MEI": "mei", "NFS-e": "nota fiscal de serviço eletrônica",
    "NF-e": "nota fiscal eletrônica", "LC": "Lei Complementar", "EC": "Emenda Constitucional",
    "IA": "i á", "BPO": "bê pê ó", "eSocial": "i social", "DAS": "dáz", "DAS-MEI": "dáz mei", "DASN": "dáz ene", "PGDAS-D": "pê gê dê á esse dê",
    "SPED": "espede", "SPEDs": "espedes", "EFD": "é efe dê", "ECD": "é cê dê", "ECF": "é cê efe", "CGIBS": "cê gê i bê esse", "IVA": "i vê á", "ZFM": "zê efe eme",
    "CRC": "cê érre cê", "CGSN": "cê gê esse ene", "CPP": "cê pê pê", "FGTS": "efe gê tê esse", "FS12": "folha de salários dos últimos doze meses", "INSS": "i ene esse esse", "DRE": "dê érre é", "NCM": "ene cê eme", "CNAE": "cê ene á é", "DCTFWeb": "dê cê tê efe web", "WhatsApp": "uatsápi", "ChatGPT": "tchat gê pê tê",
}


def _carregar_pronuncias():
    arq = C.PASTA_VOZ / "pronuncias.json"
    if arq.exists():
        try:
            PRONUNCIAS.update(json.loads(arq.read_text(encoding="utf-8")))
        except Exception:
            pass


_NUM = ["", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze", "treze",
        "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove", "vinte"]


def _romano_falado(r: str) -> str:
    """Converte algarismo romano em número falado (I -> um, II -> dois, XIV -> quatorze)."""
    v = {"I": 1, "V": 5, "X": 10, "L": 50}
    tot = 0
    for i, ch in enumerate(r):
        n = v[ch]
        tot += -n if i + 1 < len(r) and v[r[i + 1]] > n else n
    return _NUM[tot] if 0 < tot < len(_NUM) else str(tot)


def preparar_fala(texto: str) -> str:
    """Converte o texto da tela em texto falado (siglas, %, R$, datas, barras)."""
    _carregar_pronuncias()
    t = texto
    for k in sorted(PRONUNCIAS, key=len, reverse=True):
        t = re.sub(rf"(?<![\wÀ-ÿ]){re.escape(k)}(?![\wÀ-ÿ])", PRONUNCIAS[k], t)
    ordm = {"1": "primeiro", "2": "segundo", "3": "terceiro", "4": "quarto", "5": "quinto", "6": "sexto", "7": "sétimo", "8": "oitavo", "9": "nono"}
    t = re.sub(r"§\s*(\d)\s*[º°o]?", lambda m: "parágrafo " + ordm.get(m.group(1), m.group(1)), t)
    t = re.sub(r"\b[Aa]rts?\.\s*", "artigo ", t)
    t = re.sub(r"\bn[º°o]\.?\s*(?=\d)", "número ", t)
    t = re.sub(r"\b((?i:anexos?|incisos?|cap[ií]tulos?|t[ií]tulos?|se[cç][ãa]o|se[cç][õo]es))\s+((?:[IVXL]+)(?:\s*(?:,|e|a|ao|ou)\s*[IVXL]+\b)*)(?![\wÀ-ÿ])",
               lambda m: m.group(1) + " " + re.sub(r"\b[IVXL]+\b", lambda r: _romano_falado(r.group(0)), m.group(2)), t)
    letras = {"A": "a", "B": "bê", "C": "cê", "D": "dê", "E": "é", "F": "efe"}
    t = re.sub(r"(\d)-([A-F])\b", lambda m: m.group(1) + " " + letras[m.group(2)], t)
    t = re.sub(r"(\d+),(\d+)\s*%", r"\1 vírgula \2 por cento", t)
    t = re.sub(r"(\d+)\s*%", r"\1 por cento", t)
    t = re.sub(r"R\$\s*([\d.]+),(\d{2})", lambda m: f"{m.group(1).replace('.', '')} reais" + ("" if m.group(2) == "00" else f" e {int(m.group(2))} centavos"), t)
    t = re.sub(r"R\$\s*([\d.]+)", lambda m: f"{m.group(1).replace('.', '')} reais", t)
    t = re.sub(r"(\d)(\d{3})\b", r"\1\2", t)
    t = re.sub(r"(\d+)/(\d{4})", r"\1 de \2", t)
    t = re.sub(r"(\d)\s*[–—-]\s*(\d)", r"\1 a \2", t)
    t = t.replace("×", " contra ").replace("&", " e ").replace("—", ", ").replace("–", ", ")
    t = re.sub(r"\s+", " ", t).strip()
    return t


# ------------------------------------------------------------------ motores
def modelo_piper() -> Path | None:
    for p in sorted(C.PASTA_VOZ.glob("*.onnx")):
        return p
    return None


def _config_voz() -> dict:
    arq = C.PASTA_VOZ / "config.json"
    try:
        return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    except Exception:
        return {}


def modelo_kokoro():
    m, v = C.PASTA_VOZ / "kokoro-v1.0.onnx", C.PASTA_VOZ / "voices-v1.0.bin"
    return (m, v) if m.exists() and v.exists() else None


def motor_disponivel() -> str:
    pref = (os.environ.get("LFSTUDIO_MOTOR_VOZ") or _config_voz().get("motor", "")).lower()
    if pref in ("kokoro", "piper", "sapi", "espeak"):
        return pref
    if modelo_kokoro() is not None:
        try:
            import kokoro_onnx  # noqa: F401
            return "kokoro"
        except Exception:
            pass
    if sys.platform.startswith("win"):
        return "sapi"
    if modelo_piper() is not None:
        try:
            import piper  # noqa: F401
            return "piper"
        except Exception:
            pass
    if shutil.which("espeak-ng"):
        return "espeak"
    return "nenhum"


_KOKORO = {}


def _oracoes(frase: str, alvo=11, minimo=5) -> list[str]:
    """Divide frases longas nas vírgulas, em trechos de 5 a ~16 palavras, para a voz respirar como uma pessoa."""
    if len(frase.split()) <= 15:
        return [frase]
    blocos = re.split(r"(?<=[,;:])\s+", frase)
    out, atual = [], ""
    for i, b in enumerate(blocos):
        cand = (atual + " " + b).strip()
        resto = " ".join(blocos[i + 1:]).split()
        if atual and len(atual.split()) >= alvo - 3 and len(b.split()) >= 1 and len(resto) >= minimo - 1 and len(cand.split()) > alvo + 2:
            out.append(atual)
            atual = b
        else:
            atual = cand
    if atual:
        out.append(atual)
    # junta pedaços muito curtos (soam picotados)
    ok = []
    for o in out:
        if ok and len(o.split()) < minimo:
            ok[-1] = ok[-1] + " " + o
        else:
            ok.append(o)
    if len(ok) > 1 and len(ok[0].split()) < minimo:
        ok = [ok[0] + " " + ok[1]] + ok[2:]
    # segunda passada: trechos ainda longos (>18 palavras) são divididos na vírgula mais central
    final = []
    for o in ok:
        if len(o.split()) > 18:
            pts = [m.end() for m in re.finditer(r"[,;:]\s", o)]
            pts = [x for x in pts if len(o[:x].split()) >= minimo and len(o[x:].split()) >= minimo]
            if pts:
                meio = len(o) / 2
                x = min(pts, key=lambda v: abs(v - meio))
                final += [o[:x].strip(), o[x:].strip()]
                continue
        final.append(o)
    return final


def _suavizar_bordas(a: np.ndarray, sr: int, ms=8) -> np.ndarray:
    n = int(sr * ms / 1000)
    if len(a) > 2 * n:
        a = a.copy()
        a[:n] *= np.linspace(0, 1, n)
        a[-n:] *= np.linspace(1, 0, n)
    return a


def _kokoro(texto, saida: Path, vel):
    from kokoro_onnx import Kokoro
    if "k" not in _KOKORO:
        m, v = modelo_kokoro()
        _KOKORO["k"] = Kokoro(str(m), str(v))
    voz = _config_voz().get("kokoro_voz", "pf_dora")
    partes = [x.strip() for x in re.split(r"(?<=[.!?])\s+", texto) if x.strip()]
    blocos, sr = [], 24000
    humanizar = bool(_config_voz().get("humanizar", True))
    k = 0
    for parte in partes or [texto]:
        oracoes = _oracoes(parte) if humanizar else [parte]
        for j, ora in enumerate(oracoes):
            ultima = j == len(oracoes) - 1
            # variação mínima e determinística de ritmo (evita a cadência de "máquina")
            var = 1.0 + (((k * 37 + len(ora)) % 7) - 3) * 0.008
            k += 1
            if ora.endswith("?"):
                var *= 0.97
            a, sr = _KOKORO["k"].create(ora, voice=voz, speed=float(min(max(vel * var, 0.6), 1.5)), lang="pt-br")
            a = np.asarray(a, dtype=np.float32)
            blocos.append(_suavizar_bordas(a, sr))
            if ultima:
                pausa = 0.42 if ora.endswith("?") else 0.34 if ora.endswith((".", "!")) else 0.15
            else:
                pausa = 0.20 if ora.endswith((";", ":")) else 0.17
            blocos.append(np.zeros(int(sr * pausa), dtype=np.float32))
    a = np.concatenate(blocos)
    with wave.open(str(saida), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def _piper(texto, saida: Path, vel):
    modelo = modelo_piper()
    try:
        from piper import PiperVoice
        from piper.config import SynthesisConfig
        voz = _PIPER_CACHE.get(str(modelo))
        if voz is None:
            voz = _PIPER_CACHE[str(modelo)] = PiperVoice.load(str(modelo))
        cfg = SynthesisConfig(length_scale=1.0 / max(vel, 0.5))
        with wave.open(str(saida), "wb") as w:
            voz.synthesize_wav(texto, w, syn_config=cfg)
    except ImportError:
        cmd = [sys.executable, "-m", "piper", "-m", str(modelo), "-f", str(saida),
               "--length-scale", f"{1.0 / max(vel, 0.5):.3f}"]
        subprocess.run(cmd, input=texto.encode("utf-8"), check=True, capture_output=True)


_PS_SAPI = r"""
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$vs = $s.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'pt-BR' }
$f = $vs | Where-Object { $_.VoiceInfo.Gender -eq 'Female' } | Select-Object -First 1
if (-not $f) { $f = $vs | Select-Object -First 1 }
if (-not $f) { Write-Error 'Nenhuma voz pt-BR instalada'; exit 2 }
$s.SelectVoice($f.VoiceInfo.Name)
$s.Rate = [int]$args[2]
$s.SetOutputToWaveFile($args[1])
$s.Speak([IO.File]::ReadAllText($args[0], [Text.Encoding]::UTF8))
$s.Dispose()
"""


def _sapi(texto, saida: Path, vel):
    d = Path(tempfile.mkdtemp())
    (d / "t.txt").write_text(texto, encoding="utf-8")
    (d / "s.ps1").write_text(_PS_SAPI, encoding="utf-8-sig")
    rate = int(round((vel - 1.0) * 10))
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(d / "s.ps1"),
                    str(d / "t.txt"), str(saida), str(rate)], check=True, capture_output=True)
    shutil.rmtree(d, ignore_errors=True)


def _espeak(texto, saida: Path, vel):
    subprocess.run(["espeak-ng", "-v", "pt-br+f3", "-s", str(int(155 * vel)), "-p", "55", "-w", str(saida), texto],
                   check=True, capture_output=True)


def _ler_wav(arq: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(arq), "rb") as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    dt = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
    a = np.frombuffer(raw, dtype=dt).astype(np.float32)
    if sw == 1:
        a = (a - 128) / 128
    else:
        a /= float(2 ** (8 * sw - 1))
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr


def _sala() -> str:
    """Reflexões muito curtas e discretas: tiram a sensação de voz 'seca' de estúdio de síntese."""
    g = float(_config_voz().get("sala", 0.10))
    if g <= 0:
        return ""
    return f"aecho=0.85:0.88:28|53:{g:.2f}|{g * 0.6:.2f},"


def _para_44k(origem: Path, destino: Path):
    # filtro suave: corta graves inúteis, calor leve na voz, compressão gentil e volume uniforme entre cenas
    filtro = ("highpass=f=70,equalizer=f=180:t=q:w=1.0:g=1.5,equalizer=f=7500:t=q:w=1.5:g=-1.5,"
              "acompressor=threshold=0.125:ratio=2.2:attack=8:release=120," + _sala() + "loudnorm=I=-17:TP=-2:LRA=9")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(origem), "-af", filtro, "-ar", str(SR_PADRAO),
                    "-ac", "1", "-c:a", "pcm_s16le", str(destino)], check=True)


def sintetizar(texto: str, destino: Path, velocidade: float = 1.0, motor: str | None = None) -> dict:
    """Gera WAV 44,1 kHz mono. Usa cache por conteúdo. Retorna {'wav','dur','motor'}."""
    motor = motor or motor_disponivel()
    if motor == "nenhum":
        raise RuntimeError("Nenhum motor de voz disponível. Execute o instalador para baixar a voz.")
    fala = preparar_fala(texto)
    chave = hashlib.sha1(f"v4|{motor}|{_sala()}|{velocidade:.3f}|{fala}|{modelo_piper()}|{_config_voz().get('kokoro_voz', '')}".encode()).hexdigest()[:16]
    cache = destino.parent / f"voz_{chave}.wav"
    if not cache.exists():
        bruto = destino.parent / f"bruto_{chave}.wav"
        {"kokoro": _kokoro, "piper": _piper, "sapi": _sapi, "espeak": _espeak}[motor](fala, bruto, velocidade)
        _para_44k(bruto, cache)
        bruto.unlink(missing_ok=True)
    a, sr = _ler_wav(cache)
    return {"wav": cache, "dur": len(a) / sr, "motor": motor, "fala": fala}


# ------------------------------------------------------------------ tempos das palavras
def limites_fala(a: np.ndarray, sr: int, limiar=0.012):
    """Início e fim da fala (corta silêncio das pontas) e pausas internas (>=140 ms)."""
    jan = int(sr * 0.01)
    n = len(a) // jan
    if n == 0:
        return 0.0, len(a) / sr, []
    env = np.sqrt((a[: n * jan].reshape(n, jan) ** 2).mean(axis=1))
    ativo = env > max(limiar, env.max() * 0.04)
    idx = np.where(ativo)[0]
    if len(idx) == 0:
        return 0.0, len(a) / sr, []
    ini, fim = idx[0] * 0.01, (idx[-1] + 1) * 0.01
    pausas = []
    i = idx[0]
    while i <= idx[-1]:
        if not ativo[i]:
            j = i
            while j <= idx[-1] and not ativo[j]:
                j += 1
            if (j - i) * 0.01 >= 0.14:
                pausas.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return ini, fim, pausas


def tempos_palavras(texto: str, a: np.ndarray, sr: int) -> list[dict]:
    """Distribui as palavras do texto exibido sobre a fala real, ancorando nas pausas detectadas."""
    palavras = texto.split()
    if not palavras:
        return []
    ini, fim, pausas = limites_fala(a, sr)
    pesos = []
    for w in palavras:
        sp = preparar_fala(w) or w
        base = max(2, len(re.sub(r"\s", "", sp)))
        if re.search(r"[.!?]$", w):
            base += 0  # pausa tratada pelas âncoras
        pesos.append(base)
    # pausa estimada após pontuação
    extra = [0.0] * len(palavras)
    for i, w in enumerate(palavras):
        if re.search(r"[.!?…]$", w):
            extra[i] = 5.0
        elif re.search(r"[,;:]$", w):
            extra[i] = 2.5
    tot = sum(pesos) + sum(extra)
    dur = max(fim - ini, 0.1)
    # fronteiras iniciais (fim de cada palavra, antes da pausa)
    acum, fins = 0.0, []
    for p_, e in zip(pesos, extra):
        acum += p_
        fins.append(ini + acum / tot * dur)
        acum += e
    # ancora: se há pausa detectada perto do fim previsto de uma palavra com pontuação, usa o início da pausa
    ancoras = {}
    usadas = set()
    for i, w in enumerate(palavras[:-1]):
        if extra[i] > 0:
            melhor, dmin = None, 0.6
            for k, (ps, pe) in enumerate(pausas):
                if k in usadas:
                    continue
                d = abs(ps - fins[i])
                if d < dmin:
                    melhor, dmin = k, d
            if melhor is not None:
                usadas.add(melhor)
                ancoras[i] = pausas[melhor]
    # reparte linearmente entre âncoras
    pontos = [(-1, ini)]
    seg_fim = {}
    for i in sorted(ancoras):
        ps, pe = ancoras[i]
        pontos.append((i, ps))
        seg_fim[i] = pe
    pontos.append((len(palavras) - 1, fim))
    res = [None] * len(palavras)
    prev_idx, prev_t = -1, ini
    for (idx, t_fim) in pontos[1:]:
        trecho = range(prev_idx + 1, idx + 1)
        soma = sum(pesos[i] for i in trecho) or 1
        cur = prev_t
        for i in trecho:
            d = pesos[i] / soma * (t_fim - prev_t)
            res[i] = {"w": palavras[i], "t0": cur, "t1": cur + d}
            cur += d
        prev_idx, prev_t = idx, seg_fim.get(idx, t_fim)
    return res


def preparar_audio_proprio(arquivo: Path, pasta: Path) -> dict:
    """Converte qualquer áudio enviado (mp3, wav, m4a do iPhone, webm gravado no navegador...) para WAV 44,1 kHz mono,
    só com limpeza suave (graves, compressão leve e volume uniforme). Não altera tom nem velocidade da voz."""
    pasta.mkdir(parents=True, exist_ok=True)
    chave = hashlib.sha1(arquivo.read_bytes()).hexdigest()[:16]
    destino = pasta / f"proprio_{chave}.wav"
    if not destino.exists():
        filtro = "highpass=f=70,acompressor=threshold=0.125:ratio=2.0:attack=8:release=120,loudnorm=I=-17:TP=-2:LRA=9"
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(arquivo), "-vn", "-af", filtro, "-ar", str(SR_PADRAO),
                            "-ac", "1", "-c:a", "pcm_s16le", str(destino)], capture_output=True, text=True)
        if r.returncode != 0 or not destino.exists():
            raise RuntimeError(f"Não consegui ler o áudio '{arquivo.name}'. Envie MP3, WAV ou M4A. Detalhe: {r.stderr[-200:]}")
    a, sr = _ler_wav(destino)
    return {"wav": destino, "dur": len(a) / sr, "motor": "voz própria", "fala": ""}
