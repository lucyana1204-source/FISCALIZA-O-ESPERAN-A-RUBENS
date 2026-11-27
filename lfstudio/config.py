"""Configurações centrais, identidade visual e caminhos."""
from __future__ import annotations
import os
from pathlib import Path

RAIZ = Path(os.environ.get("LFSTUDIO_HOME", Path(__file__).resolve().parent.parent))
PASTA_PROJETOS = RAIZ / "projetos"
PASTA_ASSETS = RAIZ / "assets"
PASTA_LOGO = PASTA_ASSETS / "logo"
PASTA_FOTOS = PASTA_ASSETS / "fotos"
PASTA_MUSICA = PASTA_ASSETS / "musica"
PASTA_BIBLIOTECA = RAIZ / "biblioteca" / "cenas"
PASTA_VOZ = RAIZ / "voz"
PASTA_FERRAMENTAS = RAIZ / "ferramentas"
PASTA_EXEMPLOS = Path(__file__).resolve().parent.parent / "exemplos"

LARGURA, ALTURA, FPS = 1080, 1920, 30
DURACOES = (15, 30, 45, 60, 90)

# Paleta oficial: azul-marinho, dourado e branco
AZUL = (11, 31, 58)
AZUL_2 = (18, 48, 90)
AZUL_3 = (28, 66, 120)
DOURADO = (201, 162, 75)
DOURADO_CLARO = (236, 204, 124)
BRANCO = (255, 255, 255)
CINZA = (190, 200, 215)

MARCA = {
    "nome": "Lucyana Figueira",
    "assinatura": "Lucyana Figueira — Conselheira Contábil | Contadora | Tributarista",
    "whatsapp": "(11) 9.8384-7700",
    "aviso": "Conteúdo revisado e produção com auxílio de inteligência artificial.",
    "marca_dagua": "LF",
}

# Zona segura (Reels/Stories cobrem topo e rodapé com a interface do app)
MARGEM = 84
TOPO_SEGURO = 250
BASE_SEGURA = 1700
Y_CONTEUDO = (330, 1180)
Y_LEGENDA = (1250, 1500)
