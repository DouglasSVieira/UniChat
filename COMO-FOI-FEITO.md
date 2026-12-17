# UniChat — como foi feito

Página técnica do UniChat v1.0, pra quem quer saber os
bastidores. O uso normal está no [README](README.md).

## A ideia

Tradutor de chat de jogo leve e gratuito: ler o chat na
tela, traduzir na hora e deixar responder em português,
sem o peso dos tradutores comerciais (tem um aí de 16 GB).
O UniChat inteiro, com os modelos offline, fica em
~200 MB.

## Como funciona

1. **Captura** — tira foto da área do chat a cada 0,4s
   (`maim`)
2. **Leitura** — OCR com Tesseract, com segunda leitura
   com limiar pro texto colorido (linha de [MOD], por ex.)
3. **Filtro** — só entra linha de jogador no formato do
   chat; lixo de textura, HUD e linha de servidor ficam
   fora. Nome de jogador não é mutilado por cargo
4. **Tradução** — offline PT↔EN com modelos Argos/Opus-MT
   (161 MB os dois sentidos) rodando no CTranslate2;
   sem modelo instalado, cai pra internet (`trans`)
5. **Glossário** — nome de item/mod/moeda do jogo é
   protegido antes de traduzir e volta intacto
6. **Resposta** — você escreve em PT-BR e ele digita
   traduzido no chat do jogo (`xdotool`)

Interface em Python/Tkinter, visual próprio "forja
noturna", janela Compacta/Normal/Tela cheia.

## Das versões de teste à v1.0

A v1.0 nasceu de **onze versões de teste (v15 a v25)**,
testadas em chat real de jogo, uma rodada de feedback
por versão:

- **v15** — base que funcionou: OCR + tradução + resposta
- **v18** — volta à base boa depois de reconstrução que
  quebrou o que funcionava; overlay, frases rápidas, voz
- **v19** — tradução offline leve + notas
- **v20** — velocidade: não fica lento com o tempo
- **v21** — overlay abre com as últimas traduções;
  linha de mod entra
- **v22** — glossário do jogo + histórico salvo
- **v23** — rede de testes automáticos + correções
  depois de ler código aberto de tradutores que
  funcionam (OpenCircle MIT; AurexTranslator GPL só
  como ideia, sem copiar código; RST só ideias)
- **v24** — limpa sozinho quando o chat fecha;
  excluir notas
- **v25** — visual próprio + modos de janela
- **v1.0** — primeira versão pública, com 71 testes
  automáticos (`python3 testes_unichat.py`)

## Limitações honestas

- Linux apenas por enquanto
- OCR depende do texto estar legível na tela
- Frase repetida/parecida pode ser barrada pelo filtro
  anti-repetição
- RapidOCR foi testado e descartado: ~500 MB de
  dependências e ~2s por captura, pesado demais aqui

## Créditos

UniChat © cavalhero6(Doug) — Douglas S. Vieira.
Tradução e projeto de Douglas; IA ajudou na revisão e
na montagem do programa.
