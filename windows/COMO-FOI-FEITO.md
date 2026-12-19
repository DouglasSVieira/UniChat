# UniChat — como foi feito

Página técnica do UniChat v1.2, pra quem quer saber os
bastidores. O uso normal está no [README](README.md).

## A ideia

Tradutor de chat de jogo leve e gratuito: ler o chat na
tela, traduzir na hora e deixar responder em português,
de forma leve.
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

- Windows: mesmo código com camada de plataforma
  (captura Pillow, Tesseract embutido no .exe via
  PyInstaller/GitHub Actions, seleção de área desenhada,
  janela do jogo e teclas pelas APIs do Windows);
  voz pra texto por enquanto só no Linux
- OCR depende do texto estar legível na tela
- Frase repetida/parecida pode ser barrada pelo filtro
  anti-repetição
- O OCR é o Tesseract, que lê bem o chat colorido com a
  segunda leitura com limiar

## Créditos

UniChat © cavalhero6(Doug) — Douglas S. Vieira.
Tradução e projeto de Douglas; IA ajudou na revisão e
na montagem do programa.

## v1.2 — tradutor universal + launcher único

- **Língua natural**: na primeira abertura a pessoa escolhe
  de onde é / sua língua (pt/en/es/fr/de/it/ru/zh, bandeira
  + nome na própria língua), salva em `unichat_config.json`
  e trocável depois no menu. Interface principal nas 8
  línguas (`unichat_universal.py`); avisos antigos do log
  ainda podem sair em português.
- **Entrada**: detecta a língua de cada linha e traduz para
  a língua natural (linha já nela passa direto). **Saída**:
  escreve na língua natural, escolhe o destino e o programa
  traduz e envia. Offline com pivô pelo inglês (Argos não
  tem par direto com todas as línguas); modelo só da língua
  e do sentido usados, sob demanda.
- **Launcher único** (`unichat_launcher.py`, mesmo código
  Linux/Windows): um arquivo que a pessoa baixa e abre.
  Instalar/atualizar baixa o pacote do sistema
  (`unichat-app-linux.zip` / `unichat-app-windows.zip`) da
  release mais nova do GitHub (`DouglasSVieira/UniChat`,
  pre-release conta para o beta) e os modelos da língua
  escolhida, com tamanho avisado. Cada versão fica na sua
  pasta, a anterior guardada para **Voltar versão**;
  **Desinstalar** remove o programa e, só com confirmação,
  modelos/config/histórico. Extração de zip protegida contra
  caminho fora da pasta. Atualização automática real só
  funciona depois que as releases com esses pacotes forem
  publicadas; o mecanismo já aponta para elas.
- **Build**: `.github/workflows/build-release.yml` gera, em
  Windows e Linux, o launcher de um arquivo e o pacote do
  app, roda os testes e anexa os dois na release em tag.
  No Linux a captura/OCR/envio ainda usa ferramentas do
  sistema (tesseract, maim, slop, xdotool); no Windows o
  Tesseract vai embutido no app.
- Testes: 136 (Linux) e 150 (Windows), incluindo escolha de
  língua, pares cruzados (alemão lendo português, brasileiro
  respondendo em russo) e o ciclo completo do launcher
  (instalar → modelos → atualizar → voltar → desinstalar)
  em pasta temporária, sem internet.
