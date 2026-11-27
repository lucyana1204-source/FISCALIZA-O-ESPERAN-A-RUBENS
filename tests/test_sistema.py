import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from lfstudio import config as C, modelos as M, pipeline as PL, projetos as PR, render as RD
from lfstudio import revisao as RV, roteiro as RT, voz as V

PILOTO = C.PASTA_EXEMPLOS / "piloto_reforma_2027.json"
TEM_VOZ = V.motor_disponivel() != "nenhum" and shutil.which("ffmpeg")


def piloto():
    return RT.importar_texto(PILOTO.read_text(encoding="utf-8"))


def lt_falso(p, dur_cena=8.0):
    cenas, t = [], 0.0
    for c in p["cenas"]:
        ws = [{"w": w, "t0": t + 0.4 + i * 0.3, "t1": t + 0.4 + i * 0.3 + 0.28} for i, w in enumerate(c["narracao"].split()[:12])]
        cenas.append({"t0": t, "dur": dur_cena, "pre": 0.4, "fala": 4.0, "palavras": ws})
        t += dur_cena
    return {"cenas": cenas, "total": t, "alvo": p["duracao"], "fator_velocidade": 1.0, "motor_voz": "teste", "audio": ""}


def test_importar_texto_formato_simples():
    t = ("TITULO: Teste\nFONTE: EC 132/2023 | Reforma | https://x.gov.br | 27/11/2026\n\n"
         "[GANCHO]\ntitulo: Olá\nEm 2027 muda tudo.\n\n[LISTA]\nitens: escudo:Primeiro; Segundo\nTexto da lista.\n\nFinal do roteiro.")
    p = RT.importar_texto(t, "x", 30)
    assert [c["tipo"] for c in p["cenas"]] == ["gancho", "lista", "cta"]
    assert p["fontes"][0]["consulta"] == "27/11/2026"
    assert p["cenas"][1]["itens"][0] == {"icone": "escudo", "texto": "Primeiro"}


def test_rascunho_por_tema_nao_inventa_conteudo_e_bloqueia():
    p = RT.gerar_rascunho("Simples Nacional", 60)
    rel = RV.revisar(p)
    assert any(i["area"] == "pendência" for i in rel["bloqueios"])


def test_fonte_sem_data_de_consulta_bloqueia():
    p = piloto()
    rel = RV.revisar(p)
    assert any("data de consulta" in i["msg"] for i in rel["bloqueios"])
    for f in p["fontes"]:
        f["consulta"] = "27/11/2026"
    assert not [i for i in RV.revisar(p)["bloqueios"] if i["area"] == "rigor"]


def test_conteudo_legal_sem_fonte_bloqueia():
    p = piloto()
    p["fontes"] = []
    assert any("nenhuma fonte" in i["msg"] for i in RV.revisar(p)["bloqueios"])


def test_checklist_lista_numeros_e_normas():
    chk = RT.checklist(piloto())
    tipos = {i["tipo"] for i in chk}
    assert {"Ano", "Norma"} <= tipos


def test_preparar_fala():
    f = V.preparar_fala("A CBS de 0,9% e LC 214/2025, R$ 1.500,00")
    assert "cê bê esse" in f and "0 vírgula 9 por cento" in f and "214 de 2025" in f and "1500 reais" in f


def test_tempos_palavras_monotonicos():
    sr = 44100
    a = np.zeros(sr * 4, dtype=np.float32)
    rng = np.random.default_rng(1)
    a[int(0.2 * sr):int(1.5 * sr)] = rng.standard_normal(int(1.3 * sr)) * 0.2
    a[int(2.0 * sr):int(3.6 * sr)] = rng.standard_normal(int(1.6 * sr)) * 0.2
    ws = V.tempos_palavras("Primeira frase aqui. Segunda frase termina agora.", a, sr)
    assert len(ws) == 7
    assert all(b["t0"] >= x["t1"] - 1e-6 for x, b in zip(ws, ws[1:]))
    assert ws[0]["t0"] >= 0.15 and ws[-1]["t1"] <= 3.7
    assert ws[2]["t1"] <= 1.6 and ws[3]["t0"] >= 1.9  # a pausa foi respeitada


@pytest.mark.parametrize("tipo_idx", range(7))
def test_cada_cena_renderiza_sem_estouro(tipo_idx):
    p = piloto()
    p["cenas"] = [p["cenas"][tipo_idx]]
    lt = lt_falso(p)
    ctx = RD.Contexto(p, lt)
    ctx.grupos = RD.preparar_legendas(lt)
    reg, avisos = [], []
    im = RD.quadro(ctx, 7.0, reg, avisos)
    assert im.size == (1080, 1920)
    assert not avisos, avisos
    assert not [i for i in RV.revisar_layout(p, lt) if i["nivel"] == "bloqueio"]


def test_texto_longo_demais_e_detectado():
    p = piloto()
    p["cenas"][0]["titulo"] = "palavra " * 60
    lt = lt_falso(p)
    assert [i for i in RV.revisar_layout(p, lt) if i["nivel"] == "bloqueio"]


def test_aprovacao_e_invalidada_por_edicao_e_final_exige_aprovacao():
    p = piloto()
    for f in p["fontes"]:
        f["consulta"] = "27/11/2026"
    p = PR.salvar(p, "teste")
    with pytest.raises(PL.ErroFluxo):
        PL.renderizar_final(p["id"])
    with pytest.raises(PL.ErroFluxo):
        PL.aprovar(p["id"], "Alguém")  # sem prévia da versão atual
    p["aprovacao"] = {"aprovado": True, "por": "X", "data": "hoje", "hash": M.conteudo_hash(p)}
    p = PR.salvar(p, "simula aprovação")
    assert p["aprovacao"]["aprovado"]
    p["cenas"][0]["narracao"] += " Mudança."
    p = PR.salvar(p, "editado")
    assert not p["aprovacao"]["aprovado"]


def test_duracoes_validas():
    p = M.normalizar({"duracao": 50, "cenas": []})
    assert p["duracao"] in (45, 60)


@pytest.mark.skipif(not TEM_VOZ, reason="sem motor de voz/ffmpeg")
def test_pipeline_ponta_a_ponta_curto(tmp_path):
    p = piloto()
    p["duracao"] = 30
    p["cenas"] = [p["cenas"][0], p["cenas"][2], p["cenas"][6]]
    for f in p["fontes"]:
        f["consulta"] = "27/11/2026"
    p = PR.salvar(p, "e2e")
    rel = PL.gerar_previa(p["id"], video=False)
    assert rel["duracao_real"] > 5
    p = PR.carregar(p["id"])
    lt = RD.construir_linha_tempo(p, PR.pasta(p["id"]))
    saida = tmp_path / "t.mp4"
    RD.renderizar_video(p, lt, saida, previa=True, escala=0.25, procs=2)
    info = RV._ffprobe(saida)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert (v["width"], v["height"]) == (270, 480)
    assert abs(float(v["duration"]) - float(a["duration"])) < 0.2
    assert abs(float(v["duration"]) - lt["total"]) < 0.2


def test_importa_roteiro_livre_estilo_chatgpt():
    t = ("Duração sugerida: 75 a 90 segundos\nTexto de capa: Vendeu em 2026?\n\nAbertura\n\n“Você vendeu a prazo?”\n\n"
         "Desenvolvimento\n\n**Cena 1**\nA receita entra no mês da venda.\n\nFechamento\nFale com a Lucyana Figueira.\n\n"
         "Fontes\n- LC 123/2006 https://www.planalto.gov.br/x\n\nHashtags: #DAS")
    p = RT.importar_texto(t, "x", 45)
    assert p["duracao"] == 90 and p["titulo"].startswith("Vendeu")
    assert [c["tipo"] for c in p["cenas"]] == ["gancho", "texto", "cta"]
    assert p["fontes"][0]["norma"] == "LC 123/2006" and p["hashtags"] == ["#DAS"]
    assert not any("Abertura" in c["narracao"] or "Duração" in c["narracao"] for c in p["cenas"])


def test_anexos_lidos_por_extenso():
    f = V.preparar_fala
    assert f("Anexo I") == "Anexo um"
    assert f("Anexo II") == "Anexo dois"
    assert f("Anexo III") == "Anexo três"
    assert f("Anexo IV") == "Anexo quatro"
    assert f("Anexo V") == "Anexo cinco"
    assert f("Anexos I, II e III") == "Anexos um, dois e três"
    assert f("Anexo XIV") == "Anexo quatorze"
    assert f("inciso II") == "inciso dois"


def test_pronuncia_sped_e_das():
    f = V.preparar_fala
    assert f("O SPED") == "O espede"
    assert f("O DAS de dezembro") == "O dáz de dezembro"
    assert f("as notas das empresas") == "as notas das empresas"  # preposição "das" não muda


def test_fs12_lida_como_folha_de_salarios():
    assert V.preparar_fala("o PGDAS-D pede a FS12") .endswith("pede a folha de salários dos últimos doze meses")


@pytest.mark.skipif(not TEM_VOZ, reason="sem motor de voz/ffmpeg")
def test_audio_proprio_substitui_voz_e_sincroniza(tmp_path):
    import subprocess
    # simula uma gravação do usuário: tom de 3 s com pausa no meio (m4a/mp3 também são aceitos pelo ffmpeg)
    arq = tmp_path / "minha_voz.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=220:duration=1.6",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-f", "lavfi", "-i", "sine=frequency=240:duration=1.6",
                    "-filter_complex", "[0][1:a]concat=n=2:v=0:a=1[a];[a]atrim=0:1.9[b];[b][2]concat=n=2:v=0:a=1", str(arq)], check=True)
    p = piloto()
    p["cenas"] = [p["cenas"][0], p["cenas"][6]]
    p = PR.salvar(p, "audio proprio")
    pasta = PR.pasta(p["id"])
    (pasta / "audio_proprio").mkdir(exist_ok=True)
    (pasta / "audio_proprio" / "a1.mp3").write_bytes(arq.read_bytes())
    p["cenas"][0]["audio_proprio"] = "a1.mp3"
    lt = RD.construir_linha_tempo(p, pasta)
    c0 = lt["cenas"][0]
    assert c0["voz_propria"] and not lt["cenas"][1]["voz_propria"]
    assert 3.0 < c0["fala"] < 4.0  # duração real da gravação, sem aceleração
    assert "voz própria" in lt["motor_voz"]
    assert all(b["t0"] >= a["t1"] - 1e-6 for a, b in zip(c0["palavras"], c0["palavras"][1:]))


def test_modelo_em_branco_importa_e_bloqueia_ate_preencher():
    p = RT.importar_texto((C.PASTA_EXEMPLOS / "modelo_em_branco.txt").read_text(encoding="utf-8"))
    assert [c["tipo"] for c in p["cenas"]] == ["gancho", "texto", "lista", "numero", "linha_tempo", "fonte", "cta"]
    assert p["duracao"] == 60
    rel = RV.revisar(p)
    assert any(i["area"] == "pendência" for i in rel["bloqueios"])
