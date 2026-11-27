# Atualização

## Atualizar o sistema
1. Feche o LF STUDIO DIGITAL.
2. Dê duplo clique em **ATUALIZAR.bat**. Ele cria o backup (`backups\backup-AAAAMMDD-HHMM.zip`), baixa o código
   novo (quando a pasta usa Git) e atualiza as bibliotecas.
3. Abra de novo e rode o Reel piloto para conferir.

Sem Git: baixe a versão nova, copie por cima da pasta **preservando** `projetos`, `assets`, `voz`, `ferramentas`,
`biblioteca` e `.venv`, e rode ATUALIZAR.bat.

Seus projetos, logotipo, fotos e cenas da biblioteca nunca são apagados pela atualização.

## Atualizar FFmpeg
Apague `ferramentas\ffmpeg` e rode INSTALAR.bat.

## Atualizar a voz
Apague `voz\kokoro-v1.0.onnx` e rode INSTALAR.bat.

## Compatibilidade
Projetos antigos (`projeto.json`) são normalizados automaticamente ao abrir. Uma aprovação antiga continua
válida enquanto o conteúdo não for editado.

## Calendário de revisão sugerido
- **Todo mês:** reconfirmar as fontes do roteiro-base de Reforma Tributária.
- **A cada trimestre:** rodar ATUALIZAR.bat e os testes.
