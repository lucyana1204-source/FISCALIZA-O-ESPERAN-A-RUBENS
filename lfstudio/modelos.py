"""Modelo de dados do projeto (roteiro em JSON) e normalização."""
from __future__ import annotations
import copy
import re
import time
import uuid
from datetime import date

TIPOS = ["gancho", "texto", "numero", "lista", "tabela", "grafico", "linha_tempo",
         "comparativo", "foto", "fonte", "cta"]

ROTULOS = {
    "gancho": "Gancho (abertura)", "texto": "Texto com destaques", "numero": "Número animado",
    "lista": "Lista com ícones", "tabela": "Tabela", "grafico": "Gráfico de barras",
    "linha_tempo": "Linha do tempo", "comparativo": "Comparativo antes × depois",
    "foto": "Foto + frase", "fonte": "Fonte oficial", "cta": "Encerramento (CTA)",
}


def novo_id(prefixo="p"):
    return f"{prefixo}{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:4]}"


def hoje_br() -> str:
    return date.today().strftime("%d/%m/%Y")


def cena_vazia(tipo="texto") -> dict:
    base = {"id": novo_id("c"), "tipo": tipo, "narracao": "", "titulo": "", "legenda_curta": "", "audio_proprio": ""}
    extra = {
        "gancho": {"destaque": "", "subtitulo": ""},
        "texto": {"destaque": "", "itens": []},
        "numero": {"valor": "0", "prefixo": "", "sufixo": "", "rotulo": ""},
        "lista": {"itens": [{"icone": "check", "texto": ""}]},
        "tabela": {"colunas": ["", ""], "linhas": [["", ""]]},
        "grafico": {"dados": [{"rotulo": "", "valor": 0}], "sufixo": ""},
        "linha_tempo": {"marcos": [{"data": "", "texto": ""}]},
        "comparativo": {"esq_titulo": "Antes", "dir_titulo": "Depois", "esq": [], "dir": []},
        "foto": {"foto": "", "frase": ""},
        "fonte": {},
        "cta": {"chamada": "Fale com quem entende do assunto."},
    }
    base.update(extra.get(tipo, {}))
    return base


def projeto_vazio(tema="", duracao=45) -> dict:
    return {
        "id": novo_id(), "versao_modelo": 1, "titulo": tema, "tema": tema, "duracao": int(duracao),
        "origem": "manual", "mostrar_whatsapp": True, "usar_musica": True,
        "voz": {"velocidade": 1.0},
        "aprovacao": {"aprovado": False, "por": "", "data": "", "hash": ""},
        "cenas": [], "fontes": [], "legenda": "", "hashtags": [],
        "criado_em": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def normalizar(p: dict) -> dict:
    """Garante campos obrigatórios sem apagar conteúdo da usuária."""
    p = copy.deepcopy(p)
    base = projeto_vazio(p.get("tema", ""), p.get("duracao", 45))
    for k, v in base.items():
        p.setdefault(k, v)
    if int(p["duracao"]) not in (15, 30, 45, 60, 90):
        p["duracao"] = min((15, 30, 45, 60, 90), key=lambda d: abs(d - int(p["duracao"])))
    p["duracao"] = int(p["duracao"])
    for c in p["cenas"]:
        c.setdefault("id", novo_id("c"))
        c.setdefault("tipo", "texto")
        if c["tipo"] not in TIPOS:
            c["tipo"] = "texto"
        for k, v in cena_vazia(c["tipo"]).items():
            c.setdefault(k, v)
    for f in p["fontes"]:
        f.setdefault("norma", "")
        f.setdefault("descricao", "")
        f.setdefault("url", "")
        f.setdefault("consulta", "")
    return p


def conteudo_hash(p: dict) -> str:
    """Hash do conteúdo que a usuária aprovou: qualquer edição posterior invalida a aprovação."""
    import hashlib
    import json
    alvo = {"d": p["duracao"], "c": p["cenas"], "f": p["fontes"], "w": p.get("mostrar_whatsapp"),
            "l": p.get("legenda"), "h": p.get("hashtags")}
    return hashlib.sha256(json.dumps(alvo, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def narracao_total(p: dict) -> str:
    return " ".join(c.get("narracao", "") for c in p["cenas"])
