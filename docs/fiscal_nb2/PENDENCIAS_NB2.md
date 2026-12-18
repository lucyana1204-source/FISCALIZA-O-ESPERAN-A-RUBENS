# PENDENCIAS_NB2 — Grupo Rubens · período de 01/2024 a 10/2026

Arquivo de pendências do Notebook 2. Cobre só 2024 em diante (2022 e 2023 ficam com o Notebook 1, em `PENDENCIAS_PARA_REVISAO.md`).
Local: `Z:\DEPTO. FISCAL\FECHAMENTOS - 2022 A 2026\PENDENCIAS_NB2.md`
Última atualização: __/__/____ __:__

## Como usar
- Uma linha por pendência. Nunca apagar: ao resolver, mudar o Status e preencher "Resolvido em".
- Registrar empresa, mês, o que falta e por quê. Sem inventar valor.
- Pendência que depende de saldo ou de decisão do Notebook 1 recebe a categoria **A**. O Notebook 1 segrega e fecha.
- Pendência que só depende de terceiro (XML sem arquivo) ou de decisão legal da Lucyana recebe **B** ou **C**, dizendo exatamente o quê e quantos.
- O que o Notebook 2 consegue corrigir (G5, reexportar, revalidar no PVA) não é pendência para devolver: corrigir e anotar no `LOG_CORRECOES_NB2.md`.
- Nos relatórios para Fisco ou cliente, não citar folhas/S-1298 nem ferramentas. Neste arquivo interno pode.

## Categorias
| Cód. | Categoria | Quem resolve |
|---|---|---|
| A | Depende do saldo credor de dez/2023 (E110/E116, crédito do DAS que depende do saldo, EFD final do mês) | Notebook 1 |
| B | Documento de terceiro ausente (XML sem arquivo, cupom SAT sem XML, PGDAS/extrato, NF de outro mês) | Terceiro / cliente |
| C | Decisão legal ou de critério (base legal de SP duvidosa, crédito não tomado, classificação) | Lucyana |
| D | Inventário anual (fonte do estoque, valorização, Bloco H de 31/12/2023, 2024 e 2025) | Lucyana |
| E | Cadastro/PVA que não fechou em zero erros e zero advertências | Notebook 2 (devolver só se travar) |
| F | Sistema (queda do G5/AutoSky, Access Violation, empresa já ativa para o usuário) | Lucyana / suporte Contmatic |

## Status permitidos
Aberta · Em andamento · Aguardando terceiro · Aguardando Lucyana · Aguardando Notebook 1 · Resolvida · Descartada (com motivo)

## 1. Empresa em uso (aviso ao Notebook 1)
| Data/hora | Empresa | Mês | Usuário G5 | Situação |
|---|---|---|---|---|
| | | | | em uso / liberada |

## 2. Painel por empresa e mês (preencher conforme avança)
Uma linha por empresa e mês. Marcar: ok · pend · n/a. Para as 21 empresas, 01/2024 a 10/2026 (34 meses por empresa).

| Empresa | Mês | XMLs ent/saída/SAT | Itens importados | Reorganizar | DAS/PGDAS | Crédito DAS (M-1) | Apuração E110 | E116 | PVA 0/0 | Pend. (nº) |
|---|---|---|---|---|---|---|---|---|---|---|
| JLR | 01/2024 | | | | | | | | | |

Observação: crédito do DAS (SP020799 / 7.99) do mês M vai no mês M+1. Enquanto o saldo de dez/2023 não vier do Notebook 1, as colunas "Crédito DAS", "Apuração E110", "E116" e "PVA" ficam como pendência A.

## 3. Lista de pendências
| Nº | Empresa | Mês/ano | Cat. | O que falta (exato) | Qtde | Por quê | Aberta em | Dono | Status | Resolvido em | Observação |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 001 | | | | | | | | | Aberta | | |

### Exemplos de preenchimento (apagar depois)
| Nº | Empresa | Mês/ano | Cat. | O que falta | Qtde | Por quê | Dono | Status |
|---|---|---|---|---|---|---|---|---|
| 001 | Exemplo | 01/2024 | A | Apuração de ICMS e E116 | 1 mês | Depende do saldo credor de dez/2023 | Notebook 1 | Aguardando Notebook 1 |
| 002 | Exemplo | 03/2024 | B | XMLs de entrada sem arquivo | 4 NFs (chaves em anexo) | Fornecedor não enviou | Terceiro | Aguardando terceiro |
| 003 | Exemplo | 05/2024 | B | Cupons SAT sem XML | 120 | Ficam a 18% no arquivo, conforme decisão da Lucyana | Lucyana | Aberta |
| 004 | Exemplo | 06/2024 | C | Crédito de item sem base legal clara em SP | 1 NF | Na dúvida, não tomar | Lucyana | Aguardando Lucyana |
| 005 | Exemplo | 12/2024 | D | Inventário de 31/12/2024 | 1 | Fonte do estoque não definida | Lucyana | Aguardando Lucyana |

## 4. Pendências por mês, no padrão por empresa (para o Notebook 1 segregar)
Resumo gerado ao fim de cada empresa/ano:
| Empresa | Ano | A (saldo) | B (documento) | C (decisão) | D (inventário) | E (PVA) | F (sistema) |
|---|---|---|---|---|---|---|---|
| | 2024 | | | | | | |
| | 2025 | | | | | | |
| | 2026 (até 10) | | | | | | |

## 5. Pendências de inventário anual (categoria D)
| Empresa | Inventário em | Entra na EFD de | Fonte definida? | Valorização | Itens | Valor | Itens_INV importado | PVA | Status |
|---|---|---|---|---|---|---|---|---|---|
| | 31/12/2023 | fev/2024 | | | | | | | |
| | 31/12/2024 | fev/2025 | | | | | | | |
| | 31/12/2025 | fev/2026 | | | | | | | |

Obs.: o inventário de 31/12/2022 (EFD fev/2023) é do Notebook 1.

## 6. Cupons SAT e XML ausentes
| Empresa | Mês | Cupons sem XML (ficam a 18%) | Cupons com XML ausentes no G5 (lançamento manual) | Lançados? | Arquivo de apoio |
|---|---|---|---|---|---|
| | | | | | |

## 7. Quedas e paradas do sistema (categoria F)
| Data | Hora queda | Hora reabertura | Empresa/mês em andamento | Causa | Ação |
|---|---|---|---|---|---|
| | | | | | |

## 8. Dúvidas para a Lucyana
Só o que a lei da época não resolve. Dizer a competência, o fato e a pergunta objetiva.
| Nº | Empresa | Mês/ano | Pergunta | Respondida em | Resposta |
|---|---|---|---|---|---|
| | | | | | |

## 9. Passagem para o Notebook 1
| Data | Empresa | Meses entregues | O que o Notebook 1 precisa fechar | Confirmado por |
|---|---|---|---|---|
| | | | | |
