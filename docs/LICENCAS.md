# Licenças e custos

Nada neste sistema gera cobrança por vídeo, usa API paga ou exige nova assinatura. Resumo do que é usado
(confirme as licenças vigentes antes de redistribuir o sistema ou usar fora da sua operação):

| Componente | Uso | Licença |
|---|---|---|
| Python | Linguagem | PSF (livre) |
| Pillow | Desenho dos quadros | HPND (livre) |
| NumPy | Áudio | BSD |
| FFmpeg (build Gyan/BtbN) | Vídeo e áudio | GPL (uso como programa externo; o vídeo gerado é seu) |
| Kokoro-82M (modelo) e kokoro-onnx | Voz feminina pt-BR (`pf_dora`) | Apache-2.0 / MIT |
| espeakng-loader / phonemizer | Fonética da voz | GPL-3.0, usados localmente |
| onnxruntime | Executa a voz | MIT |
| Microsoft Maria (opcional) | Voz de reserva do Windows | Licença do Windows |
| Piper (opcional) | Motor alternativo | GPL-3.0; os modelos pt-BR têm licenças próprias (consulte o MODEL_CARD) |
| Trilha sonora | Gerada por código neste sistema | Original, sem direitos de terceiros |
| Fonte Arial | Texto dos quadros | Já licenciada com o Windows |

## Decisões técnicas relevantes
- **Voz:** a especificação pede narração feminina. As vozes pt-BR oficiais do Piper são todas masculinas, então o
  motor principal é o Kokoro (voz feminina `pf_dora`). O Piper segue suportado como opção.
- **Remotion:** não foi usado. Ele exige Node.js e um navegador embutido, e a licença é paga para empresas acima
  de 3 pessoas. A Contábil Guapira e a 8ITO Serviços Integrados devem somar os sócios e colaboradores antes de
  qualquer decisão. O motor deste sistema (Python + Pillow + FFmpeg) produz o mesmo resultado, sem essa dúvida.
- **IA no conteúdo:** o aviso "revisado e produção com auxílio de inteligência artificial" está em todos os quadros.
  Ele só é verdadeiro se você de fato revisar. A aprovação humana é obrigatória por isso.
- **Imagem:** use apenas fotos e logotipo de que você detém os direitos.
