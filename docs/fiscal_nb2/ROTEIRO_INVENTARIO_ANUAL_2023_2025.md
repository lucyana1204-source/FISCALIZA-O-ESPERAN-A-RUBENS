# Roteiro — Inventário anual (Bloco H) de 31/12/2023, 31/12/2024 e 31/12/2025
Grupo Rubens · Contábil Guapira · Notebook 2

Este roteiro cobre o inventário de final de período (motivo 01). Não é o inventário de evento (motivo 04) feito em 2022 para o crédito de estoque.

## 1. Onde cada inventário entra

| Inventário em | Vai na EFD de | Empresa ativa em | Quem faz |
|---|---|---|---|
| 31/12/2022 | fev/2023 | 28/02/2023 | Notebook 1 (fora deste roteiro; ver §8) |
| 31/12/2023 | fev/2024 | 29/02/2024 | Notebook 2 |
| 31/12/2024 | fev/2025 | 28/02/2025 | Notebook 2 |
| 31/12/2025 | fev/2026 | 28/02/2026 | Notebook 2 |

- Total: 21 empresas × 3 anos = 63 inventários. Piratininga só tem efeito a partir de 01/09/2023, então o primeiro inventário anual dela também é o de 31/12/2023.
- A Luciana Naumes teve crédito de estoque zero em 2022. Isso não dispensa o inventário anual, que é obrigação à parte. Confirmar com a Lucyana se ela tem estoque a informar.
- Piratininga: o inventário de evento de 31/08/2023 (motivo 04) é do Notebook 1.
- Prazo e motivo: confirmar no Guia Prático da EFD ICMS/IPI vigente e na norma paulista, antes de transmitir. Registrar a versão do Guia consultada na pasta da empresa.

## 2. Definições que dependem da Lucyana (não presumir)
1. **Fonte do estoque físico final** de cada empresa em 31/12: contagem, contabilidade (conta 1.1.04.01), DEFIS ou NFs. Sem fonte definida, o inventário vira pendência e não se inventa valor.
2. **Critério de valorização.** Em 2022 foi PEPS pelas entradas mais recentes, com demonstrativo por NF. Manter o mesmo critério nos três anos, salvo decisão em contrário.
3. **Conta contábil do H010.** Usar 1.1.04.01 (ESTOQUE DE MERCADORIAS PARA REVENDA), como em 2022.
4. **Propriedade (IND_PROP)**: 0 (próprio) como padrão. Mercadoria de terceiros em poder da empresa, ou da empresa em poder de terceiros, só com documento que comprove.

## 3. Preparação (pode ser feita sem depender do saldo de dez/2023)
Por empresa e por ano:
1. Reunir a posição de estoque em 31/12 (quantidade, unidade, valor unitário e total por item), conforme a fonte definida no §2.
2. Para valorização por PEPS, rodar o levantamento pelas NFs de entrada mais recentes. Os XMLs são varridos inclusive dentro de ZIPs e pastas comuns. Gerar o demonstrativo por NF.
3. Rodar `inv_gen.py` ajustando CNPJ, pasta da empresa e ano. Ele gera a planilha `Itens_INV_<EMP>_<AAAA>.xlsx` e o `Inventario_<EMP>_<AAAA>.csv`.
4. Conferir antes de importar:
   - total do CSV = total do demonstrativo (diferença de centavos por arredondamento é aceitável);
   - NCM com 8 dígitos e pontos, sem vazio nem 99999999;
   - unidade preenchida, sem UN duplicada;
   - códigos novos `INV` não colidem com códigos de fornecedores ou com os códigos INV de 2022.
5. Anotar o resultado em `RETOMADA_NB2.md` e qualquer falta em `PENDENCIAS_NB2.md`.

## 4. Execução no G5 (por empresa, um ano de cada vez)
Pré-requisito: o mês de fev do ano seguinte tem de estar recomposto, ou seja, janeiro e fevereiro fechados e a apuração de fevereiro feita. A apuração e o saldo credor dependem do saldo de dez/2023 (Notebook 1). Sem ele, fazer as etapas 1 a 4 e deixar a exportação final como pendência.

1. Ativar a empresa em **31/12** do ano do inventário.
2. Cadastro > Itens > Importação: `\\tsclient\z\...\Itens_INV_<EMP>_<AAAA>.xlsx`, marcando "Atualiza Cadastro de Itens". Fechar e reabrir a tela entre planilhas.
3. Escrituração > Inventário > Importação Lançamento Inventário – em Excel: CSV `;` com os títulos reais do G5 (os de 2022 servem de modelo; se der "Títulos incorretos", lançar 1 item de teste, exportar o modelo e depois excluir o teste). Marcar "Atualiza Lançamento de Inventário". Os avisos "(99000) Imposto de ICMS não confere" podem ser aceitos.
4. Conferir em Lançar Movimento Inventário: quantidade de itens e total do rodapé.
5. Ativar a empresa no último dia de **fevereiro**. Rodar a apuração (Apur. ICMS - Web > Visualizar) antes de exportar.
6. Guias > Exportação SPED ICMS/IPI: mês fev (2–2), **Inventário Data = 31/12/AAAA**, **Motivo 01**. Diretório digitado como `\\tsclient\z\...\<EMP>\02-<AAAA+1>` (nunca F:\PHOENIX).
7. Ajustar o arquivo exportado (o G5 não preenche o COD_CTA):
   - preencher H010.COD_CTA = 1.1.04.01 em todos os itens;
   - incluir `|0500|DT|01|A|4|1.1.04.01|ESTOQUE DE MERCADORIAS PARA REVENDA|` (7 campos), com a data conforme o padrão já validado em 2022;
   - reajustar 0990, 9900, 9990 e 9999;
   - ordem dos blocos: 0, C, D, E, G, **H**, K, 1, 9. O H vem antes do K;
   - usar `patch_h.py` se o E110 do G5 bater com o arquivo validado, ou `merge_h.py` se divergir.
8. PVA: Fechar escrituração aberta (Ctrl+F) → importar de `C:\Temp\A4\` → Sim → Atualizar Tabelas: **Cancelar** → validar. Meta: zero erros e zero advertências.
9. Salvar o PDF como `PVA_validado_<APELIDO>_02<AAAA+1>_inventario.pdf` e o arquivo como `EFD_<APELIDO>_02<AAAA+1>_blocoH_validado.txt`.
10. Registrar na `RETOMADA_NB2.md`: empresa, ano, nº de itens, valor total, E110, E116 ou saldo credor, e horário.

## 5. Pontos de atenção
- Tempo: a importação do inventário é lenta (cerca de 48 itens/min) e sem barra de progresso. A exportação com Bloco H leva cerca de 25 min. Não rodar duas coisas ao mesmo tempo. Empresas grandes (JLR tinha 3.188 itens em 2022) pedem horário noturno.
- Reiniciar o G5 pelo X antes de cada empresa. Não trocar de rede durante a importação.
- O H020 só entra se o Guia exigir para o motivo 01. Verificar no Guia vigente. Se o G5 gerar H020 e o PVA acusar erro, ajustar conforme a mensagem.
- Cascata: se a EFD de fevereiro mudar o E110 ou o E116 de fev, os meses seguintes que dependem de saldo precisam ser revistos.
- Não lançar crédito de estoque nesses inventários. O crédito de 2022 foi do evento de exclusão e já está lançado. O inventário anual é só informativo.
- Empresa ativa na data errada gera arquivo incompleto. Conferir sempre o último dia do mês antes de exportar.
- Nada de assinar nem transmitir. Deixar o arquivo e o PDF prontos para a Lucyana.
- Nenhum documento que sair para o Fisco ou cliente cita ferramentas ou automação. Propriedades dos arquivos = "Contábil Guapira".

## 6. Ordem sugerida de trabalho
1. Preparação (§3) das 21 empresas para 31/12/2023, enquanto o saldo de dez/2023 não vem.
2. Execução (§4) para cada empresa assim que o Notebook 1 liberar o saldo e fev/2024 estiver recomposto.
3. Repetir para 2024 e 2025.
4. Começar pelas empresas pequenas (menos itens), deixando JLR, Ferraz, Vida, Taipas e Lua Nova para o fim.

## 7. Checklist por empresa/ano (copiar para `RETOMADA_NB2.md`)
- [ ] Fonte do estoque definida pela Lucyana
- [ ] Demonstrativo por NF gerado e total conferido
- [ ] Itens_INV importado
- [ ] Inventário importado e total conferido no rodapé
- [ ] fev recomposto e apuração feita
- [ ] Exportação com data 31/12 e motivo 01
- [ ] COD_CTA e 0500 ajustados, blocos na ordem certa
- [ ] PVA 0 erros / 0 advertências
- [ ] PDF e txt salvos na pasta de fev
- [ ] Registrado na RETOMADA_NB2

## 8. Lacuna a resolver
O inventário de 31/12/2022, que vai na EFD de fev/2023, não está no LEIA-ME e é do escopo do Notebook 1. Vale confirmar com a Lucyana se ele já está planejado. Se a vedação do sócio valer em 2022, ele é exigido também.
