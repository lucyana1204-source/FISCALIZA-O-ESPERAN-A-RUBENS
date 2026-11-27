# Utilização

## 1. Novo / Projetos
Três caminhos:
- **Roteiro revisado (recomendado):** cole o texto revisado no ChatGPT e clique em *Criar a partir do roteiro colado*.
- **Rascunho do tema:** gera só a estrutura, com `[PREENCHER]`. Você completa com o conteúdo revisado.
- **Reel piloto:** abre o exemplo "A importância do contador na Reforma Tributária de 2027".

Escolha a duração: **15, 30, 45, 60 ou 90 s**. O sistema ajusta pausas e, se preciso, acelera a fala até 1,3×.
Se o texto for longo demais, a revisão avisa para cortar.

### Formato do roteiro em texto
Blocos separados por linha em branco. Um bloco pode começar com `[TIPO]` e ter linhas `chave: valor`.
Linhas sem chave viram a narração. Sem marcação, o primeiro bloco vira gancho e o último, encerramento.

```
TITULO: A importância do contador na Reforma de 2027
DURACAO: 60
FONTE: LC 214/2025 | Institui IBS, CBS e IS | https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm | 27/11/2026
HASHTAGS: #ReformaTributaria #Contabilidade

[GANCHO]
titulo: 2027 muda as regras do jogo
destaque: 2027
Em 2027, a Reforma Tributária entra de vez na rotina da sua empresa.

[NUMERO]
titulo: Alíquota de teste da CBS
valor: 0,9
sufixo: %
rotulo: CBS em 2026
Em 2026, a CBS teve alíquota de teste de 0,9 por cento.

[LISTA]
titulo: O que o contador faz
itens: lupa:Enquadra cada produto; engrenagem:Ajusta o sistema; moeda:Apura créditos
Texto narrado desta cena.
```

Tipos: `gancho`, `texto`, `numero`, `lista`, `tabela`, `grafico`, `linha_tempo`, `comparativo`, `foto`, `fonte`, `cta`.
Chaves por tipo: `titulo`, `destaque`, `valor/prefixo/sufixo/rotulo` (número), `itens` (separados por `;`),
`colunas` e `linhas` (células por `|`, linhas por `;`), `dados` (`rótulo=valor;`), `marcos` (`data=texto;`),
`esq/dir/esq_titulo/dir_titulo`, `foto/frase`, `chamada`. Também aceita o JSON completo (veja `exemplos/`).
Ícones: check, alerta, calendario, documento, moeda, balanca, escudo, engrenagem, relogio, grafico, pessoa,
predio, lupa, seta, lampada, cadeado, estrela.

## 2. Roteiro e cenas
Edite título na tela, narração e campos de cada cena. Use ↑ ↓ para reordenar, **Duplicar**, **✕** e
**Salvar na biblioteca** para reaproveitar a cena depois. Cadastre as **Fontes oficiais** no fim da página.
O salvamento é automático.

### Sua própria voz (opcional)
Em cada cena da aba 2 há o bloco **Voz desta cena**: **● Gravar agora** (microfone do computador, permita o acesso
no navegador), **Enviar arquivo de áudio** (MP3, WAV, M4A etc.) e **Voltar à voz do sistema**. Veja [VOZES.md](VOZES.md).
Leia exatamente o texto da narração da cena; a legenda segue esse texto.

## 3. Prévia
Gera quadros-chave (rápido) e um vídeo em meia resolução com a marca "PRÉVIA — NÃO APROVADO". Mostra narração,
legendas e animações exatas. Refaça a prévia após cada edição.

## 4. Revisão e aprovação
- **Pendências bloqueantes:** `[PREENCHER]`, fonte sem data de consulta, conteúdo legal sem fonte, texto cortado,
  duração acima do limite, falha de sincronia.
- **Avisos:** logotipo ou foto ausente, voz de teste, fala acelerada, cena longa, consulta antiga (> 60 dias).
- **Checklist legal:** todo número, data, norma e prazo do roteiro. Confira cada um na fonte oficial.
- **Aprovação:** só libera com a prévia da versão atual e zero bloqueios. Registra nome, data e um código do conteúdo.
  Editar qualquer coisa depois cancela a aprovação.
- **Renderizar versão final:** gera `projetos\<id>\saida\` com `reel.mp4`, `capa.png`, `legenda.txt`, `seo.json`,
  `hashtags.txt`, `aprovacao.txt`, `relatorio_revisao.json` e `contato.png` (folha de quadros).

A revisão automática do arquivo final confere resolução 1080×1920, H.264/AAC, 30 fps, igualdade de duração entre
áudio e vídeo e quadros pretos ou vazios.

## 5. Publicação
Legenda pronta (editável) com gancho, tópicos, fontes, chamada para o WhatsApp, assinatura, aviso de IA e hashtags,
mais SEO (título, descrição, palavras-chave, texto alternativo).

## Marca
- **Logotipo:** PNG transparente. Aparece no topo e no encerramento. Sem logotipo, entra um texto provisório.
- **Fotos:** só redimensionadas na mesma proporção e recortadas nas bordas. Nenhum filtro ou deformação.
- **Música:** o sistema gera uma trilha original, livre de direitos. Para usar a sua, coloque um MP3/WAV em
  `assets\musica` (use só música que tenha licença).
- **Pronúncia:** para ajustar a leitura de uma sigla, crie `voz\pronuncias.json`, por exemplo `{"CGIBS": "cê gê i bê esse"}`.

## Identidade aplicada em todos os quadros
Logotipo e marca-d'água LF, assinatura "Lucyana Figueira — Conselheira Contábil | Contadora | Tributarista",
aviso "Conteúdo revisado e produção com auxílio de inteligência artificial." e, no encerramento, o WhatsApp
(opcional, no cabeçalho do projeto).
