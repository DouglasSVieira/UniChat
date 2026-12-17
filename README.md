# UniChat — tradutor de chat de jogos

**Versão 1.0** · Linux · gratuito

O UniChat lê o chat do jogo na tela e traduz pra português
em tempo real. Você escreve em português, ele envia traduzido
no chat do jogo. Feito pra quem joga em servidor gringo e
quer entender e responder sem sair do jogo.

![UniChat v1.0](capturas/unichat-v1.0.png)

## O que ele faz

- Traduz o chat do jogo (inglês → português) enquanto você joga
- Você responde em português e ele envia traduzido no chat
- **Tradução offline** PT↔EN: depois de instalar os modelos
  uma vez, traduz sem internet e sem pesar (161 MB os dois
  sentidos — nada de baixar 16 GB)
- Overlay arrastável por cima do jogo, com histórico
- Frases rápidas, notas pra salvar frase e voz pra texto
- Janela do seu jeito: Compacta, Normal ou Tela cheia
- Limpa sozinho quando o chat do jogo fecha
- Nome de item/mod do jogo não é traduzido errado
  (High Voltage continua High Voltage)

## Instalação (Linux)

1. Baixe o UniChat e descompacte em `~/tradutor-7dtd`
2. Instale as dependências do sistema (uma vez só):

   ```
   sudo apt install tesseract-ocr maim slop xdotool translate-shell python3-tk
   ```

3. Pra tradução offline (uma vez só, baixa ~200 MB):

   ```
   bash ~/tradutor-7dtd/instalar-offline.sh
   ```

4. Abra o tradutor:

   ```
   python3 ~/tradutor-7dtd/tradutor_chat.py
   ```

## Como usar

1. Abra o jogo em **janela sem borda** (não tela cheia
   exclusiva, senão o tradutor não fica por cima)
2. Clique em **Detectar** e selecione a área do chat
3. Clique em **Iniciar** — as traduções aparecem na janela
4. Pra responder: escreva em português e aperte **Enviar**

## Créditos

UniChat © cavalhero6(Doug) — Douglas S. Vieira

Projeto gratuito, feito pra comunidade. Se o UniChat te
ajudou e quiser apoiar, aceito Pix de qualquer valor
(opcional, sem obrigação nenhuma). Obrigado!

---

Deu problema? Veja [BUGS-E-PROBLEMAS.md](BUGS-E-PROBLEMAS.md)

Quer saber como foi feito? Veja [COMO-FOI-FEITO.md](COMO-FOI-FEITO.md)
