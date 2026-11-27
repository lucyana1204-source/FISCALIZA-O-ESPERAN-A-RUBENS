# LF STUDIO DIGITAL — Fábrica de Reels Contábeis e Tributários

Sistema local para transformar um tema ou um roteiro já revisado em um Reel vertical (MP4 1080 × 1920, 30 fps)
com narração feminina em português do Brasil, legendas sincronizadas, animações de texto, números, tabelas,
gráficos e ícones, na identidade azul-marinho, dourado e branco de Lucyana Figueira.

Tudo roda no seu computador. Não usa API paga, não cobra por vídeo e não exige assinatura nova.

## Como começar (Windows)

1. Dê duplo clique em **INSTALAR.bat** (uma vez). Ele instala Python, FFmpeg e a voz feminina, tudo gratuito.
2. Dê duplo clique em **LF STUDIO DIGITAL** na Área de Trabalho (ou em **INICIAR.bat**).
3. No navegador: aba **Marca** (carregue o logotipo e as fotos) → **Novo / Projetos** → **Reel piloto**.

Guias completos em [`docs/`](docs): [Instalação](docs/INSTALACAO.md) · [Utilização](docs/USO.md) ·
[Manutenção](docs/MANUTENCAO.md) · [Atualização](docs/ATUALIZACAO.md) · [Licenças](docs/LICENCAS.md).

## Fluxo

```
Tema ou roteiro revisado → cenas editáveis → prévia (vídeo + quadros) → revisão automática
→ checklist legal → APROVAÇÃO HUMANA → MP4 final + capa + legenda + SEO + hashtags
```

A versão final só é gerada depois da sua aprovação, e qualquer edição posterior cancela a aprovação.

## Regras de rigor técnico embutidas

- O sistema **não inventa** legislação, alíquotas, prazos ou obrigações. O rascunho por tema traz só a estrutura,
  com marcadores `[PREENCHER]` que bloqueiam a versão final.
- Roteiros revisados no ChatGPT entram por colagem, com as referências legais preservadas.
- Fontes oficiais exigem link e **data de consulta**; sem a data, a versão final é bloqueada.
- A revisão gera um checklist com todo número, data, norma e prazo do roteiro para conferência linha a linha.

## Estrutura

| Pasta/arquivo | Conteúdo |
|---|---|
| `lfstudio/` | Código (interface, voz, animações, revisão, publicação) |
| `biblioteca/cenas/` | Cenas animadas reutilizáveis |
| `exemplos/` | Roteiro do Reel piloto e prévia gerada |
| `assets/logo`, `assets/fotos`, `assets/musica` | Sua marca (carregada pela aba Marca) |
| `voz/` | Modelo de voz baixado pelo instalador |
| `projetos/` | Histórico: cada Reel em uma pasta |
| `instalador/`, `*.bat` | Instalação, inicialização e atualização no Windows |
| `tests/` | Testes automáticos (`python -m pytest tests`) |
