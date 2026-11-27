# Manutenção

## Rotina
- **Backup:** copie `projetos\`, `assets\` e `biblioteca\`. O `ATUALIZAR.bat` já faz um zip em `backups\`.
- **Espaço:** cada Reel final ocupa cerca de 10 a 20 MB. Apague projetos antigos pela aba Histórico.
- **Diagnóstico:** `.venv\Scripts\python -m lfstudio diagnostico`.
- **Testes:** `.venv\Scripts\python -m pytest tests` (instale antes `pip install pytest`).

## Onde mexer
| Quero mudar | Arquivo |
|---|---|
| Cores, assinatura, WhatsApp, aviso, margens | `lfstudio\config.py` |
| Aparência ou animação de uma cena | `lfstudio\cenas.py` |
| Logotipo, legenda, marca-d'água, transições, fundo | `lfstudio\render.py` |
| Regras da revisão automática | `lfstudio\revisao.py` |
| Ganchos e estrutura do rascunho por tema | `lfstudio\roteiro.py` |
| Pronúncia de siglas | `voz\pronuncias.json` ou `lfstudio\voz.py` |
| Legenda, SEO e hashtags | `lfstudio\publicacao.py` |
| Trilha sonora gerada | `lfstudio\audio.py` |

Para alterações, abra a pasta no Claude Code (assinatura Max) e peça a mudança em português. Rode os testes depois.

## Trocar a voz
Em `voz\config.json`: `{"kokoro_voz": "pf_dora"}` (outras pt-BR do pacote: `pm_alex`, `pm_santa`, que são masculinas).
Para forçar outro motor: `{"motor": "sapi"}` (Microsoft Maria), `"piper"` ou `"kokoro"`.

## Problemas comuns
| Problema | Causa provável | Ação |
|---|---|---|
| Texto cortado ou pendência "visual" | Texto longo para a cena | Encurte o texto ou divida a cena |
| Fala acelerada demais | Roteiro longo para a duração | Corte palavras ou escolha 60/90 s |
| Sigla lida errado | Falta pronúncia | Adicione em `voz\pronuncias.json` |
| Renderização lenta | Poucos núcleos de CPU | Feche outros programas; 60 s levam 1 a 3 min |
| Porta ocupada | Outra janela aberta | O sistema escolhe a próxima porta sozinho |

## Conformidade do conteúdo
A cada 60 dias reconfirme as fontes (o sistema avisa). A regulamentação da Reforma Tributária continua mudando:
nunca reaproveite um roteiro antigo sem conferir a vigência.
