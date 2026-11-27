"""Entrada de roteiros: importação de texto/JSON, rascunho por tema (offline) e checklist legal."""
from __future__ import annotations
import json
import re
from . import modelos as M

# ------------------------------------------------------------------ importação
CHAVES = {"titulo", "destaque", "narracao", "valor", "prefixo", "sufixo", "rotulo", "itens", "colunas",
          "linhas", "dados", "marcos", "esq", "dir", "esq_titulo", "dir_titulo", "frase", "foto",
          "chamada", "legenda_curta", "subtitulo"}
ICONES_PADRAO = ["check", "escudo", "engrenagem", "moeda", "documento", "lupa", "relogio", "grafico"]


def _lista(v):
    return [x.strip() for x in re.split(r";|\n", v) if x.strip()]


def _aplicar(c: dict, k: str, v: str):
    v = v.strip()
    if k == "itens":
        itens = []
        for i, it in enumerate(_lista(v)):
            if ":" in it and it.split(":", 1)[0].strip().lower() in __import__("lfstudio.icones", fromlist=["NOMES"]).NOMES:
                ic, tx = it.split(":", 1)
                itens.append({"icone": ic.strip().lower(), "texto": tx.strip()})
            else:
                itens.append({"icone": ICONES_PADRAO[i % len(ICONES_PADRAO)], "texto": it})
        c["itens"] = itens if c["tipo"] == "lista" else [i["texto"] for i in itens]
    elif k == "colunas":
        c["colunas"] = [x.strip() for x in v.split("|")]
    elif k == "linhas":
        c["linhas"] = [[x.strip() for x in l.split("|")] for l in _lista(v)]
    elif k == "dados":
        out = []
        for l in _lista(v):
            if "=" in l:
                a, b = l.rsplit("=", 1)
                out.append({"rotulo": a.strip(), "valor": _num(b)})
        c["dados"] = out
    elif k == "marcos":
        out = []
        for l in _lista(v):
            a, _, b = l.partition("=")
            out.append({"data": a.strip(), "texto": b.strip()})
        c["marcos"] = out
    elif k in ("esq", "dir"):
        c[k] = _lista(v)
    else:
        c[k] = v


def _num(s):
    s = s.strip().replace("%", "").replace("R$", "").strip()
    try:
        return float(s.replace(".", "").replace(",", ".")) if "," in s else float(s)
    except ValueError:
        return 0.0


def importar_texto(texto: str, tema: str = "", duracao: int = 45) -> dict:
    """Aceita JSON completo ou o roteiro em texto simples (revisado no ChatGPT, por exemplo).

    Formato texto: blocos separados por linha em branco. Cada bloco pode começar com [TIPO] e ter linhas
    `chave: valor`. Linhas sem chave viram narração. Linhas globais: TITULO:, DURACAO:, FONTE: norma | descrição | url | data.
    """
    texto = texto.strip().lstrip(chr(0xFEFF))
    texto = "\n".join(l for l in texto.splitlines() if not l.lstrip().startswith("//")).strip()
    if texto.startswith("{"):
        return M.normalizar(json.loads(texto))
    if not re.search(r"^\[(\w+)\]", texto, re.M) and not re.search(r"^FONTE\s*:", texto, re.M):
        return _importar_livre(texto, tema, duracao)
    p = M.projeto_vazio(tema, duracao)
    p["origem"] = "importado"
    p["fontes"] = []
    blocos = re.split(r"\n\s*\n", texto)
    for b in blocos:
        linhas = [l.rstrip() for l in b.strip().splitlines() if l.strip()]
        if not linhas:
            continue
        tipo = None
        c = None
        narr: list[str] = []
        resto = []
        for l in linhas:
            m = re.match(r"^\[(\w+)\]\s*(.*)$", l)
            if m and not tipo and m.group(1).lower() in M.TIPOS:
                tipo = m.group(1).lower()
                if m.group(2):
                    resto.append(m.group(2))
                continue
            resto.append(l)
        globais = [l for l in resto if re.match(r"^(TITULO|T[IÍ]TULO DO REEL|DURACAO|DURAÇÃO|FONTE|HASHTAGS|LEGENDA)\s*:", l, re.I) and tipo is None]
        if globais:
            for l in globais:
                k, _, v = l.partition(":")
                k = k.strip().upper().replace("Í", "I").replace("Ã", "A")
                if k.startswith("TITULO"):
                    p["titulo"] = v.strip()
                elif k.startswith("DURACAO"):
                    d = re.sub(r"\D", "", v)
                    if d:
                        p["duracao"] = int(d)
                elif k == "FONTE":
                    partes = [x.strip() for x in v.split("|")]
                    partes += [""] * (4 - len(partes))
                    p["fontes"].append({"norma": partes[0], "descricao": partes[1], "url": partes[2],
                                        "consulta": re.sub(r"(?i)consulta\s*", "", partes[3])})
                elif k == "HASHTAGS":
                    p["hashtags"] = [h if h.startswith("#") else "#" + h for h in re.split(r"[\s,;]+", v.strip()) if h]
                elif k == "LEGENDA":
                    p["legenda"] = v.strip()
            resto = [l for l in resto if l not in globais]
            if not resto:
                continue
        c = M.cena_vazia(tipo or "texto")
        for l in resto:
            m = re.match(r"^(\w+)\s*:\s*(.*)$", l)
            if m and m.group(1).lower() in CHAVES:
                _aplicar(c, m.group(1).lower(), m.group(2))
            else:
                narr.append(l.strip())
        if narr:
            c["narracao"] = (c.get("narracao", "") + " " + " ".join(narr)).strip()
        p["cenas"].append(c)
    # tipos automáticos para texto sem marcação
    n = len(p["cenas"])
    for i, c in enumerate(p["cenas"]):
        if c["tipo"] == "texto" and not c.get("destaque") and not c.get("itens"):
            if i == 0:
                c["tipo"] = "gancho"
            elif i == n - 1 and n > 2:
                c["tipo"] = "cta"
        if not c.get("titulo") and c["narracao"]:
            c["titulo"] = _resumir(c["narracao"])
    if not p["titulo"] and p["cenas"]:
        p["titulo"] = p["cenas"][0].get("titulo", tema)
    return M.normalizar(p)


def _resumir(narr: str, maximo=60) -> str:
    primeira = re.split(r"(?<=[.!?])\s", narr.strip())[0]
    if len(primeira) <= maximo:
        return primeira.rstrip(".")
    palavras = primeira.split()
    out = ""
    for w in palavras:
        if len(out) + len(w) + 1 > maximo:
            break
        out += (" " if out else "") + w
    return out.rstrip(",;:")


# ------------------------------------------------------------------ rascunho por tema
GANCHOS = [
    "Você sabe o que {tema} muda no seu dia a dia?",
    "Pare de rolar: {tema} pode afetar o seu caixa.",
    "Ninguém te explicou {tema} do jeito certo. Eu explico.",
    "{tema}: o erro que muita empresa comete sem perceber.",
    "Três pontos sobre {tema} que você precisa conhecer.",
    "Antes de decidir qualquer coisa, entenda {tema}.",
]
N_CENAS = {15: 3, 30: 4, 45: 6, 60: 7, 90: 9}


def gerar_rascunho(tema: str, duracao: int = 45) -> dict:
    """Rascunho ESTRUTURAL, sem conteúdo legal. Os trechos [PREENCHER] bloqueiam a versão final até a revisão."""
    tema = tema.strip().rstrip(".?!")
    p = M.projeto_vazio(tema, duracao)
    p["origem"] = "rascunho_modelo"
    n = N_CENAS.get(int(duracao), 6)
    g = GANCHOS[sum(map(ord, tema)) % len(GANCHOS)].format(tema=tema)
    cenas = [dict(M.cena_vazia("gancho"), narracao=g, titulo=g.rstrip("?."), destaque=tema.split()[0] if tema else "")]
    meio = n - 2
    modelos = [
        ("texto", "O que é, em uma frase", "[PREENCHER: explicação curta e correta sobre {t}, com a referência legal revisada.]"),
        ("lista", "O que muda na prática", "[PREENCHER: três efeitos práticos de {t} para o cliente.]"),
        ("numero", "O número que importa", "[PREENCHER: dado oficial sobre {t}, com a fonte e a data.]"),
        ("linha_tempo", "Quando começa", "[PREENCHER: prazos e datas oficiais de {t}.]"),
        ("comparativo", "Antes e depois", "[PREENCHER: comparação entre a regra anterior e a atual de {t}.]"),
        ("fonte", "Base oficial", "Tudo isso tem base oficial. Veja as fontes consultadas na tela e na legenda."),
        ("texto", "O que fazer agora", "[PREENCHER: o primeiro passo recomendado sobre {t}.]"),
    ]
    for i in range(meio):
        tipo, titulo, narr = modelos[i % len(modelos)]
        c = M.cena_vazia(tipo)
        c["titulo"] = titulo
        c["narracao"] = narr.format(t=tema)
        if tipo == "lista":
            c["itens"] = [{"icone": "check", "texto": "[PREENCHER]"}] * 3
        cenas.append(c)
    cta = M.cena_vazia("cta")
    cta["titulo"] = "Fale com quem entende"
    cta["narracao"] = "Quer entender como isso afeta o seu negócio? Fale com a Lucyana Figueira."
    cenas.append(cta)
    p["cenas"] = cenas
    p["titulo"] = tema
    return M.normalizar(p)


# ------------------------------------------------------------------ checklist de conferência legal
_PADROES = {
    "Percentual": r"\d+(?:[.,]\d+)?\s?%",
    "Valor em R$": r"R\$\s?[\d.]+(?:,\d{2})?",
    "Data": r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",
    "Ano": r"\b20[2-4]\d\b",
    "Norma": r"\b(?:Lei(?: Complementar)?|LC|EC|Emenda Constitucional|Decreto|Instru[cç][ãa]o Normativa|IN|Resolu[cç][ãa]o|Portaria|Conv[êe]nio|Ajuste SINIEF)\s*(?:n[ºo°.]*\s*)?\d[\d.]*(?:/\d{2,4})?",
    "Artigo": r"\b[Aa]rt(?:igo|s?\.)\s*\d+[ºo°]?",
    "Prazo": r"\b(?:até|em)\s+dia\s+\d{1,2}\b|\b\d+\s+(?:dias|meses|anos)\b",
}
TERMOS_LEGAIS = re.compile(r"\b(lei|lc|ec|emenda|decreto|instru[cç][ãa]o normativa|al[ií]quota|prazo|obriga[cç][ãa]o|"
                           r"multa|tribut|imposto|cbs|ibs|icms|iss|pis|cofins|ipi|irpf|irpj|csll|simples)\b", re.I)


def checklist(p: dict) -> list[dict]:
    """Lista tudo o que é número, data, norma ou prazo, para conferência humana linha a linha."""
    itens = []
    for i, c in enumerate(p["cenas"], 1):
        textos = [("narração", c.get("narracao", "")), ("título", c.get("titulo", "")),
                  ("destaque", c.get("destaque", ""))]
        textos += [("item", x if isinstance(x, str) else x.get("texto", "")) for x in c.get("itens", [])]
        textos += [("marco", f"{m.get('data','')} {m.get('texto','')}") for m in c.get("marcos", [])]
        textos += [("tabela", " ".join(l)) for l in c.get("linhas", [])]
        textos += [("gráfico", f"{d.get('rotulo','')} {d.get('valor','')}") for d in c.get("dados", [])]
        if c["tipo"] == "numero":
            textos.append(("número", f"{c.get('prefixo','')}{c.get('valor','')}{c.get('sufixo','')} {c.get('rotulo','')}"))
        vistos = set()
        for origem, t in textos:
            for nome, rx in _PADROES.items():
                for m in re.finditer(rx, t or ""):
                    chave = (nome, m.group(0).strip())
                    if chave in vistos:
                        continue
                    vistos.add(chave)
                    itens.append({"cena": i, "tipo_cena": c["tipo"], "tipo": nome, "trecho": m.group(0).strip(),
                                  "origem": origem})
    return itens


def tem_afirmacao_legal(p: dict) -> bool:
    for c in p["cenas"]:
        if c["tipo"] in ("fonte",):
            continue
        if TERMOS_LEGAIS.search(c.get("narracao", "")) or TERMOS_LEGAIS.search(c.get("titulo", "")):
            return True
    return False


# ------------------------------------------------------------------ roteiro "livre" (estilo ChatGPT)
_SECOES = [
    (r"abertura|gancho|in[ií]cio|introdu[cç][ãa]o|primeiros segundos", "gancho"),
    (r"fechamento|encerramento|conclus[ãa]o|cta|chamada( para a[cç][ãa]o)?|final", "cta"),
    (r"legenda( do post)?|texto da legenda", "legenda"),
    (r"hashtags?", "hashtags"),
    (r"fontes?( oficiais)?|refer[eê]ncias( legais)?|base legal", "fontes"),
    (r"observa[cç][õo]es?|aviso|nota|checklist|revis[ãa]o|sugest[õo]es?", "ignorar"),
    (r"desenvolvimento|contexto|explica[cç][ãa]o|exemplo( pr[aá]tico)?|cena\s*\d+|bloco\s*\d+|parte\s*\d+|passo\s*\d+|ponto\s*\d+|roteiro", "texto"),
]


def _tipo_secao(linha: str):
    l = re.sub(r"^[#*\s\d.)\-–—:]+", "", linha.strip())
    l = re.sub(r"[*#:]+\s*$", "", l).strip()
    l = re.sub(r"\s*[\(\[].*[\)\]]\s*$", "", l).strip().lower()
    if not l or len(l) > 40 or l.endswith((".", "?", "!")):
        return None
    for rx, tipo in _SECOES:
        if re.fullmatch(rf"(?:{rx})(?:\s*[-–—:]\s*.*)?", l):
            return tipo
    return None


def _limpar(l: str) -> str:
    l = l.replace("“", "").replace("”", "").replace("\"", "").replace("**", "").replace("__", "")
    l = re.sub(r"^\s*[#>]+\s*", "", l)
    l = re.sub(r"^\s*[-*•]\s+", "", l)
    return l.strip()


def _dividir(par: str, max_pal=42) -> list[str]:
    frases = re.split(r"(?<=[.!?])\s+", par.strip())
    out, atual = [], []
    for f in frases:
        if atual and len(" ".join(atual + [f]).split()) > max_pal:
            out.append(" ".join(atual))
            atual = []
        atual.append(f)
    if atual:
        out.append(" ".join(atual))
    return out


def _importar_livre(texto: str, tema: str, duracao: int) -> dict:
    p = M.projeto_vazio(tema, duracao)
    p["origem"] = "importado"
    secao, cur = "texto", []
    secoes: list[tuple[str, list[str]]] = []

    def fechar():
        nonlocal cur
        if cur:
            secoes.append((secao, cur))
        cur = []

    for bruto in texto.splitlines():
        lin = _limpar(bruto)
        if not lin:
            cur.append("")
            continue
        m = re.match(r"^(dura[cç][ãa]o( sugerida)?|tempo)\s*:\s*(.*)$", lin, re.I)
        if m:
            nums = [int(n) for n in re.findall(r"\d+", m.group(3))]
            if nums:
                p["duracao"] = min((15, 30, 45, 60, 90), key=lambda d: abs(d - max(nums)))
            continue
        m = re.match(r"^(texto de capa|t[ií]tulo( do reel| do v[ií]deo)?|capa)\s*:\s*(.+)$", lin, re.I)
        if m:
            p["titulo"] = m.group(3).strip()
            continue
        m = re.match(r"^(legenda|hashtags?)\s*:\s*(.+)$", lin, re.I)
        if m:
            if m.group(1).lower().startswith("hash"):
                p["hashtags"] = re.findall(r"#\w+", m.group(2))
            else:
                p["legenda"] = m.group(2).strip()
            continue
        t = _tipo_secao(lin)
        if t:
            fechar()
            secao = t
            continue
        cur.append(lin)
    fechar()
    for tipo, linhas in secoes:
        corpo = "\n".join(linhas).strip()
        if not corpo or tipo == "ignorar":
            continue
        if tipo == "legenda":
            p["legenda"] = corpo
        elif tipo == "hashtags":
            p["hashtags"] = re.findall(r"#\w+", corpo)
        elif tipo == "fontes":
            for l in corpo.splitlines():
                l = l.strip()
                if not l:
                    continue
                url = re.search(r"https?://\S+", l)
                norma = re.search(_PADROES["Norma"], l)
                p["fontes"].append({"norma": (norma.group(0) if norma else l.split(" - ")[0].split(":")[0])[:60],
                                    "descricao": re.sub(r"https?://\S+", "", l).strip(" -–:;")[:140],
                                    "url": url.group(0).rstrip(".,;)") if url else "", "consulta": ""})
        else:
            for par in re.split(r"\n\s*\n", corpo):
                par = " ".join(x.strip() for x in par.splitlines() if x.strip())
                if not par:
                    continue
                for pedaco in (_dividir(par) if tipo != "cta" else [par]):
                    c = M.cena_vazia(tipo if tipo in ("gancho", "cta") and not any(x["tipo"] == tipo for x in p["cenas"]) else "texto")
                    c["narracao"] = pedaco
                    c["titulo"] = _resumir(pedaco)
                    if c["tipo"] == "cta":
                        c["chamada"] = _resumir(pedaco, 80)
                    p["cenas"].append(c)
    if p["cenas"]:
        if p["cenas"][0]["tipo"] != "gancho":
            p["cenas"][0]["tipo"] = "gancho"
        if p["cenas"][-1]["tipo"] != "cta" and len(p["cenas"]) > 2:
            p["cenas"][-1]["tipo"] = "cta"
            p["cenas"][-1]["chamada"] = _resumir(p["cenas"][-1]["narracao"], 80)
        if not p["titulo"]:
            p["titulo"] = p["cenas"][0]["titulo"]
    p["tema"] = p["tema"] or p["titulo"]
    return M.normalizar(p)
