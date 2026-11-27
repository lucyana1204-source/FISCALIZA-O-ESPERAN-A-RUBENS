"""Interface local (navegador) servida apenas em 127.0.0.1. Sem dependências externas."""
from __future__ import annotations
import base64
import json
import mimetypes
import re
import shutil
import threading
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from . import __version__
from . import config as C
from . import icones, modelos as M, roteiro as RT, voz as V
from . import pipeline as PL
from . import projetos as PR
from . import publicacao as PUB

WEB = Path(__file__).parent / "web"
JOBS: dict[str, dict] = {}
LOCK = threading.Lock()
EXTS_IMG = {".png", ".jpg", ".jpeg", ".webp"}


def _job(fn, *args) -> str:
    jid = M.novo_id("j")
    JOBS[jid] = {"estado": "rodando", "fracao": 0.0, "msg": "Iniciando…", "erro": None}

    def prog(etapa, fracao, msg):
        JOBS[jid].update(fracao=float(fracao), msg=msg, etapa=etapa)

    def run():
        try:
            JOBS[jid]["resultado"] = fn(*args, prog)
            JOBS[jid].update(estado="concluido", fracao=1.0, msg="Concluído")
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            JOBS[jid].update(estado="erro", erro=str(e), msg=str(e))

    threading.Thread(target=run, daemon=True).start()
    return jid


def _estado():
    import shutil as sh
    fotos = sorted(f.name for f in C.PASTA_FOTOS.glob("*.*") if f.suffix.lower() in EXTS_IMG)
    logos = sorted(f.name for f in C.PASTA_LOGO.glob("*.*") if f.suffix.lower() in EXTS_IMG)
    return {"versao": __version__, "ffmpeg": bool(sh.which("ffmpeg")), "motor_voz": V.motor_disponivel(),
            "logos": logos, "fotos": fotos, "duracoes": list(C.DURACOES), "tipos": M.TIPOS, "rotulos": M.ROTULOS,
            "icones": icones.NOMES, "marca": C.MARCA}


class H(BaseHTTPRequestHandler):
    server_version = "LFStudio"

    def log_message(self, *a):  # silencioso
        pass

    # ---------- util ----------
    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def _corpo(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}") if n else {}

    def _arquivo(self, caminho: Path):
        if not caminho.is_file():
            return self._json({"erro": "arquivo não encontrado"}, 404)
        tam = caminho.stat().st_size
        tipo = mimetypes.guess_type(str(caminho))[0] or "application/octet-stream"
        ini, fim, code = 0, tam - 1, 200
        r = self.headers.get("Range")
        if r:
            m = re.match(r"bytes=(\d*)-(\d*)", r)
            if m:
                if m.group(1):
                    ini = int(m.group(1))
                if m.group(2):
                    fim = min(int(m.group(2)), tam - 1)
                code = 206
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(fim - ini + 1))
        if code == 206:
            self.send_header("Content-Range", f"bytes {ini}-{fim}/{tam}")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with open(caminho, "rb") as f:
            f.seek(ini)
            resto = fim - ini + 1
            while resto > 0:
                bloco = f.read(min(1 << 20, resto))
                if not bloco:
                    break
                try:
                    self.wfile.write(bloco)
                except (BrokenPipeError, ConnectionResetError):
                    break
                resto -= len(bloco)

    # ---------- roteamento ----------
    def do_GET(self):
        self._rota("GET")

    def do_POST(self):
        self._rota("POST")

    def do_PUT(self):
        self._rota("PUT")

    def do_DELETE(self):
        self._rota("DELETE")

    def _rota(self, met):
        caminho = unquote(urlparse(self.path).path)
        try:
            if met == "GET" and caminho in ("/", "/index.html"):
                return self._arquivo(WEB / "index.html")
            if caminho.startswith("/arquivos/") and met == "GET":
                _, _, pid, *resto = caminho.split("/")
                alvo = (PR.pasta(pid) / "/".join(resto)).resolve()
                if PR.pasta(pid).resolve() not in alvo.parents:
                    return self._json({"erro": "caminho inválido"}, 400)
                return self._arquivo(alvo)
            if caminho.startswith("/marca/") and met == "GET":
                _, _, tipo, nome = caminho.split("/", 3)
                base = C.PASTA_LOGO if tipo == "logo" else C.PASTA_FOTOS
                alvo = (base / nome).resolve()
                if base.resolve() not in alvo.parents:
                    return self._json({"erro": "caminho inválido"}, 400)
                return self._arquivo(alvo)
            if caminho.startswith("/api/"):
                return self._api(met, caminho[5:].strip("/").split("/"))
            self._json({"erro": "não encontrado"}, 404)
        except PL.ErroFluxo as e:
            self._json({"erro": str(e)}, 409)
        except (FileNotFoundError, KeyError) as e:
            self._json({"erro": f"não encontrado: {e}"}, 404)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            self._json({"erro": str(e)}, 500)

    def _api(self, met, seg):
        a = seg[0]
        if a == "estado" and met == "GET":
            return self._json(_estado())
        if a == "jobs" and met == "GET":
            return self._json(JOBS.get(seg[1], {"estado": "desconhecido"}))
        if a == "exemplos" and met == "GET":
            if len(seg) == 1:
                return self._json(sorted(f.stem for f in C.PASTA_EXEMPLOS.glob("*.txt")))
            arq = C.PASTA_EXEMPLOS / (re.sub(r"[^\w\-]", "", seg[1]) + ".txt")
            return self._json({"texto": arq.read_text(encoding="utf-8")})
        if a == "projetos":
            return self._api_projetos(met, seg[1:])
        if a == "biblioteca":
            if met == "GET" and len(seg) == 1:
                return self._json(PR.biblioteca())
            if met == "GET":
                return self._json(PR.cena_da_biblioteca(seg[1]))
            if met == "POST":
                b = self._corpo()
                return self._json({"arquivo": PR.salvar_na_biblioteca(b["nome"], b.get("descricao", ""), b["cena"])})
        if a == "marca" and met == "POST":
            b = self._corpo()
            nome = re.sub(r"[^\w.\-]", "_", b["nome"])
            ext = Path(nome).suffix.lower()
            if ext not in EXTS_IMG:
                return self._json({"erro": "Envie PNG, JPG ou WEBP."}, 400)
            pasta = C.PASTA_LOGO if seg[1] == "logo" else C.PASTA_FOTOS
            pasta.mkdir(parents=True, exist_ok=True)
            if seg[1] == "logo":  # um único logotipo oficial ativo
                for f in pasta.glob("*.*"):
                    f.unlink()
            (pasta / nome).write_bytes(base64.b64decode(b["dados"].split(",")[-1]))
            return self._json({"ok": True})
        if a == "marca" and met == "DELETE":
            pasta = C.PASTA_LOGO if seg[1] == "logo" else C.PASTA_FOTOS
            (pasta / re.sub(r"[^\w.\-]", "_", seg[2])).unlink(missing_ok=True)
            return self._json({"ok": True})
        self._json({"erro": "rota desconhecida"}, 404)

    def _api_projetos(self, met, seg):
        if not seg:
            if met == "GET":
                return self._json(PR.listar())
            b = self._corpo()
            tema, dur = b.get("tema", "").strip(), int(b.get("duracao", 45))
            modo = b.get("modo", "rascunho")
            if modo == "texto":
                p = RT.importar_texto(b.get("texto", ""), tema, dur)
                # a duração escrita no próprio roteiro (DURACAO:/Duração sugerida:) tem prioridade sobre a caixa da tela
                if not re.search(r"^\W*dura[cç][ãa]o", b.get("texto", ""), re.I | re.M) and not b.get("texto", "").lstrip().startswith("{"):
                    p["duracao"] = int(b.get("duracao", p["duracao"]))
            elif modo == "piloto":
                p = RT.importar_texto((C.PASTA_EXEMPLOS / "piloto_reforma_2027.json").read_text(encoding="utf-8"))
            else:
                if not tema:
                    return self._json({"erro": "Informe o tema."}, 400)
                p = RT.gerar_rascunho(tema, dur)
            if not p.get("tema"):
                p["tema"] = tema or p.get("titulo", "")
            return self._json(PR.salvar(p, f"criado ({modo})"))
        pid = seg[0]
        acao = seg[1] if len(seg) > 1 else None
        if acao is None:
            if met == "GET":
                return self._json(PR.carregar(pid))
            if met == "PUT":
                return self._json(PR.salvar(self._corpo(), "editado"))
            if met == "DELETE":
                PR.excluir(pid)
                return self._json({"ok": True})
        if acao == "audio" and len(seg) >= 3:
            cid = re.sub(r"[^\w\-]", "", seg[2])
            p = PR.carregar(pid)
            c = next((x for x in p["cenas"] if x["id"] == cid), None)
            if c is None:
                return self._json({"erro": "cena não encontrada"}, 404)
            pasta_a = PR.pasta(pid) / "audio_proprio"
            if met == "POST":
                b = self._corpo()
                ext = Path(re.sub(r"[^\w.\-]", "_", b.get("nome", "audio.webm"))).suffix.lower()
                if ext not in {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".opus", ".webm", ".flac", ".mp4", ".caf"}:
                    return self._json({"erro": "Formato não aceito. Envie MP3, WAV, M4A, AAC, OGG ou WEBM."}, 400)
                dados = base64.b64decode(b["dados"].split(",")[-1])
                if len(dados) > 60 * 1024 * 1024:
                    return self._json({"erro": "Arquivo grande demais (máximo 60 MB)."}, 400)
                pasta_a.mkdir(parents=True, exist_ok=True)
                nome = f"{cid}_{M.novo_id('a')[-8:]}{ext}"
                (pasta_a / nome).write_bytes(dados)
                try:
                    V.preparar_audio_proprio(pasta_a / nome, PR.pasta(pid))  # valida agora, não na hora de renderizar
                except RuntimeError as e:
                    (pasta_a / nome).unlink(missing_ok=True)
                    return self._json({"erro": str(e)}, 400)
                c["audio_proprio"] = nome
                return self._json(PR.salvar(p, f"áudio próprio enviado (cena {p['cenas'].index(c) + 1})"))
            if met == "DELETE":
                c["audio_proprio"] = ""
                return self._json(PR.salvar(p, f"áudio próprio removido (cena {p['cenas'].index(c) + 1})"))
        if acao == "duplicar":
            return self._json(PR.duplicar(pid))
        if acao == "previa":
            return self._json({"job": _job(PL.gerar_previa, pid)})
        if acao == "final":
            return self._json({"job": _job(PL.renderizar_final, pid)})
        if acao == "aprovar":
            return self._json(PL.aprovar(pid, self._corpo().get("nome", "")))
        if acao == "revogar":
            return self._json(PL.revogar(pid))
        if acao == "revisao":
            p = PR.carregar(pid)
            rel = PL.revisao_atual(pid)
            return self._json({"revisao": rel, "atualizada": bool(rel) and rel.get("hash_conteudo") == M.conteudo_hash(p),
                               "checklist": RT.checklist(p)})
        if acao == "publicacao":
            p = PR.carregar(pid)
            return self._json({"legenda": p.get("legenda") or PUB.legenda(p), "hashtags": PUB.hashtags(p), "seo": PUB.seo(p)})
        if acao == "quadros":
            qd = PR.pasta(pid) / "quadros"
            return self._json(sorted(f.name for f in qd.glob("*.jpg")) if qd.exists() else [])
        if acao == "saidas":
            sd = PR.pasta(pid) / "saida"
            return self._json(sorted(f.name for f in sd.glob("*")) if sd.exists() else [])
        self._json({"erro": "rota desconhecida"}, 404)


def iniciar(porta=8765, abrir=True):
    for d in (C.PASTA_PROJETOS, C.PASTA_LOGO, C.PASTA_FOTOS, C.PASTA_MUSICA, C.PASTA_BIBLIOTECA):
        d.mkdir(parents=True, exist_ok=True)
    srv = None
    for p in range(porta, porta + 20):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", p), H)
            porta = p
            break
        except OSError:
            continue
    if srv is None:
        raise SystemExit("Não foi possível abrir uma porta local.")
    url = f"http://127.0.0.1:{porta}/"
    print(f"\n  LF STUDIO DIGITAL v{__version__} em {url}\n  Feche esta janela para encerrar.\n")
    if abrir:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
