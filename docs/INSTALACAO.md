# Instalação (Windows 10/11)

## O que você precisa
- Windows 10 ou 11, 8 GB de RAM (16 GB é melhor), 3 GB livres em disco e internet apenas na instalação.
- Nenhum conhecimento de programação.

## Passo a passo
1. Copie a pasta do sistema para um local simples, por exemplo `C:\LFStudio` (evite pastas do OneDrive).
2. Dê duplo clique em **INSTALAR.bat**. Se o Windows perguntar, escolha "Mais informações → Executar assim mesmo".
3. Aguarde. O instalador faz, nesta ordem:
   1. verifica o Python 3.10 a 3.13 e instala o 3.12 pelo `winget` se faltar (gratuito);
   2. baixa o FFmpeg para `ferramentas\ffmpeg` (gratuito);
   3. cria o ambiente isolado `.venv` e instala as bibliotecas;
   4. baixa a voz feminina Kokoro (cerca de 350 MB, uma vez);
   5. roda o diagnóstico e cria o ícone **LF STUDIO DIGITAL** (azul e dourado) na Área de Trabalho e no Menu Iniciar. Se o ícone sumir, dê duplo clique em CRIAR_ICONE.bat.
4. No final deve aparecer **TUDO PRONTO**.

## Primeiro uso
1. Abra o atalho. O navegador abre em `http://127.0.0.1:8765` (só o seu computador acessa).
2. Aba **Marca**: envie o logotipo oficial estendido (PNG transparente) e suas fotografias originais.
3. Aba **Novo / Projetos**: clique em **Abrir Reel piloto** e siga as abas 2 a 4.

## Se algo falhar
| Sintoma | Solução |
|---|---|
| "Python não encontrado" | Instale em python.org marcando **Add to PATH** e rode INSTALAR.bat de novo |
| Download interrompido | Rode INSTALAR.bat outra vez; ele retoma o que falta |
| Selo "FFmpeg ausente" no topo | Rode INSTALAR.bat; confira se existe `ferramentas\ffmpeg\bin\ffmpeg.exe` |
| Selo "Voz: espeak" ou "nenhum" | A voz não foi baixada: rode INSTALAR.bat; confira `voz\kokoro-v1.0.onnx` (≈310 MB) |
| Antivírus bloqueia | Libere a pasta do sistema; os arquivos são só scripts e bibliotecas |

Para checar tudo de uma vez: abra um Prompt na pasta e rode `.venv\Scripts\python -m lfstudio diagnostico`.

## Voz de reserva
Se a voz Kokoro não estiver instalada, o sistema usa a voz **Microsoft Maria** (pt-BR) do Windows, offline.
Ela precisa do idioma Português (Brasil) instalado em Configurações → Hora e idioma → Voz.

## Se o ícone não aparecer (método manual, sempre funciona)
1. Abra a pasta `C:\LFStudio` no Explorador de Arquivos.
2. Clique com o botão direito em **INICIAR.bat** → **Mostrar mais opções** (Windows 11) → **Enviar para** → **Área de trabalho (criar atalho)**.
3. Na Área de Trabalho, clique com o botão direito no atalho → **Propriedades** → **Alterar Ícone…** → **Procurar…**.
4. Vá até `C:\LFStudio\lfstudio\web`, escolha **lf_studio.ico** → **Abrir** → **OK** → **OK**.
5. Se quiser, clique com o botão direito no atalho e escolha **Renomear** para "LF STUDIO DIGITAL".
