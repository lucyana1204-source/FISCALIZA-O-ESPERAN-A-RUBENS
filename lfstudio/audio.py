"""Trilha sonora original gerada por código (sem direitos autorais), efeitos de transição e mixagem."""
from __future__ import annotations
import wave
from pathlib import Path
import numpy as np

SR = 44100


def _env(n, ataque=0.02, rel=0.3):
    e = np.ones(n, dtype=np.float32)
    a, r = int(ataque * SR), int(rel * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e


def gerar_trilha(dur: float, semente=7) -> np.ndarray:
    """Pad harmônico suave em Lá menor (Am-F-C-G) com arpejo discreto. Original, livre de royalties."""
    rng = np.random.default_rng(semente)
    n = int(dur * SR)
    t = np.arange(n) / SR
    acordes = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
    comp = 4.0
    out = np.zeros(n, dtype=np.float32)
    for k in range(int(dur / comp) + 1):
        i0, i1 = int(k * comp * SR), min(n, int((k + 1) * comp * SR))
        if i0 >= n:
            break
        tt = t[i0:i1] - t[i0]
        acorde = acordes[k % 4]
        seg = np.zeros(i1 - i0, dtype=np.float32)
        for f in acorde:
            for det in (-0.4, 0.0, 0.4):
                seg += np.sin(2 * np.pi * (f + det) * tt) * 0.12
            seg += np.sin(2 * np.pi * f / 2 * tt) * 0.10
        seg *= np.clip(np.minimum(tt / 0.8, (comp - tt) / 0.8 + 0.0), 0, 1)
        out[i0:i1] += seg
        # arpejo
        for j, f in enumerate(acorde * 2):
            ini = int((j * comp / 6) * SR)
            if ini + int(0.6 * SR) > len(seg):
                break
            m = int(0.6 * SR)
            nota = np.sin(2 * np.pi * f * 2 * np.arange(m) / SR) * np.exp(-np.arange(m) / (0.18 * SR)) * 0.06
            out[i0 + ini:i0 + ini + m] += nota.astype(np.float32)
    out *= _env(n, 1.5, 2.0)
    pico = np.abs(out).max() or 1
    return (out / pico * 0.5).astype(np.float32)


def whoosh(dur=0.45, semente=1) -> np.ndarray:
    rng = np.random.default_rng(semente)
    n = int(dur * SR)
    ruido = rng.standard_normal(n).astype(np.float32)
    k = 60
    suave = np.convolve(ruido, np.ones(k) / k, mode="same")  # passa-baixa
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    return (suave * env * 6).astype(np.float32)


def mixar(voz: np.ndarray, total: float, transicoes: list[float], usar_musica=True,
          musica_arquivo: Path | None = None) -> np.ndarray:
    n = int(total * SR)
    mix = np.zeros(n, dtype=np.float32)
    v = voz[:n]
    mix[: len(v)] += v
    if usar_musica:
        if musica_arquivo and musica_arquivo.exists():
            m = _ler(musica_arquivo)
            m = np.tile(m, int(np.ceil(n / max(len(m), 1))))[:n]
            m = m / (np.abs(m).max() or 1) * 0.5
            m *= _env(n, 1.0, 1.5)
        else:
            m = gerar_trilha(total)
        # ducking: reduz a música enquanto há voz
        jan = int(0.05 * SR)
        nj = n // jan + 1
        pad = np.zeros(nj * jan, dtype=np.float32)
        pad[: len(v)] = np.abs(v)
        env = pad.reshape(nj, jan).mean(axis=1)
        falando = np.convolve((env > 0.01).astype(np.float32), np.ones(8) / 8, mode="same")
        ganho = 0.20 - 0.12 * falando
        ganho = np.repeat(ganho, jan)[:n]
        mix += m[:n] * ganho[: len(m[:n])]
    w = whoosh()
    for t in transicoes:
        i = max(0, int((t - 0.2) * SR))
        seg = w[: max(0, min(len(w), n - i))]
        mix[i:i + len(seg)] += seg * 0.18
    pico = np.abs(mix).max()
    if pico > 0.97:
        mix = mix / pico * 0.97
    return mix


def _ler(arq: Path) -> np.ndarray:
    import subprocess, tempfile
    tmp = Path(tempfile.mkdtemp()) / "m.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(arq), "-ar", str(SR), "-ac", "1", str(tmp)], check=True)
    return ler_wav(tmp)


def ler_wav(arq: Path) -> np.ndarray:
    with wave.open(str(arq), "rb") as w:
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def salvar_wav(a: np.ndarray, arq: Path):
    with wave.open(str(arq), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
