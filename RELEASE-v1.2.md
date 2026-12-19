# UniChat v1.2 — tradutor universal, um arquivo só 🌍

O UniChat não é mais só para brasileiro falar com
estrangeiro. Agora ele é para **todo mundo**: você escolhe
a sua língua uma vez, lê o chat do jogo traduzido para
ela e responde nela — o UniChat traduz para a língua que
você escolher enviar.

Línguas: português, inglês, espanhol, francês, alemão,
italiano, russo e chinês. A língua de cada mensagem é
detectada sozinha e aparece marcada, por exemplo `[de]`
para alemão. Dá para trocar a sua língua a qualquer hora
no menu "Minha língua".

## Como começar (um arquivo só)

1. Baixe o **UniChat-Launcher-Linux** aqui embaixo
2. Abra o launcher e escolha a sua língua (bandeira + nome)
3. Clique em **Instalar** — ele baixa o UniChat e os
   modelos da sua língua, com o tamanho avisado na tela
4. Clique em **Abrir o UniChat**

Atualizar, voltar para a versão anterior e desinstalar
também é tudo pelo launcher. Nada de descompactar arquivo
nem copiar pasta por cima. Suas notas, histórico e área do
chat ficam como estão ao atualizar.

No Linux, a leitura do chat usa ferramentas do sistema.
Se faltar alguma, instale uma vez só:
`sudo apt install tesseract-ocr maim slop xdotool translate-shell python3-tk`

## Como funciona o tamanho

A tradução funciona **offline** depois que os modelos da
sua língua baixam uma vez. Cada língua extra só baixa o
modelo dela se você usar (de ~65 a ~285 MB por língua, uma
vez só) — ninguém baixa tudo sem precisar. Enquanto o
modelo baixa, a tradução usa a internet normalmente.

Baixou uma língua que não usa mais? No botão **Línguas
instaladas** do launcher você vê quanto cada língua ocupa
e remove a que não quer, liberando o espaço. Se usar essa
língua de novo, ela baixa outra vez.

## Testado

- 161 testes automáticos passando no Linux (e 175 na
  versão Windows, que está em beta)
- Escolha de língua, pares cruzados (alemão lendo
  português, brasileiro respondendo em russo) e o ciclo
  completo do launcher: instalar, atualizar, voltar
  versão, desinstalar e remover línguas

## Créditos

UniChat © cavalhero6(Doug) — Douglas S. Vieira

Projeto gratuito, feito para a comunidade. Se o UniChat te
ajudou e quiser apoiar, aceito Pix de qualquer valor
(opcional, sem obrigação nenhuma). Obrigado!

---

# UniChat Windows — Beta de teste 🧪🌍

O UniChat chegou ao Windows em **beta de teste** — e agora
ele é um **tradutor universal**: não é só para brasileiro
falar com estrangeiro. Seja você de onde for, você lê o
chat do jogo **na sua língua** e responde nela, e o
UniChat traduz para a língua que você escolher.

Línguas: português, inglês, espanhol, francês, alemão,
italiano, russo e chinês. A língua de cada mensagem é
detectada sozinha.

Ela ainda não é a versão final: pode ter problemas, e é
justamente para isso que esse beta existe. Se você usa
Windows e joga em servidor de outro país, seu teste ajuda
muito.

## Como testar (um arquivo só)

1. Baixe o **UniChat-Launcher-Windows.exe** aqui embaixo
2. Abra com dois cliques e escolha a sua língua
   (bandeira + nome)
3. Clique em **Instalar** — ele baixa o UniChat e os
   modelos da sua língua, com o tamanho avisado na tela.
   Depois disso traduz sem internet. Outras línguas só
   baixam se você usar
4. Clique em **Abrir o UniChat**, abra o jogo em
   **janela sem borda**, clique em **Detectar**, selecione
   a área do chat e clique em **Iniciar**

Atualizar, voltar para a versão anterior e desinstalar
também é tudo pelo launcher, nos botões dele. Nada de
descompactar arquivo nem copiar pasta por cima.

Baixou uma língua que não usa mais? No botão **Línguas
instaladas** do launcher você vê quanto cada língua ocupa
e remove a que não quer, liberando o espaço. Se usar essa
língua de novo, ela baixa outra vez.

Se o Windows mostrar um aviso azul de "aplicativo não
reconhecido" (SmartScreen), é porque o programa é novo e
sem assinatura paga: clique em **Mais informações** e
depois em **Executar assim mesmo**.

## O que já foi testado

- 175 testes automáticos passando (tradução nas 8 línguas,
  leitura do chat, janela, teclas de envio, download dos
  modelos, escolha de língua, instalar/atualizar/voltar/
  desinstalar e remover línguas pelo launcher)
- A mesma base da versão Linux, que já está publicada e
  em uso

## O que ainda falta testar (é aqui que você ajuda!)

- Abrir o launcher e o programa em PCs Windows de verdade,
  de configurações diferentes
- Traduzir por cima de jogos diferentes, em janela sem borda
- Enviar a resposta traduzida no chat de cada jogo
- O aviso do SmartScreen e a primeira abertura completa

## Deu problema? Conta pra gente

Abra um relato na aba **Issues** deste repositório e
informe: sua versão do Windows, o jogo, em qual passo
quebrou, o que aconteceu e, se puder, um print da tela.
Não precisa saber programar — contar o que aconteceu já
ajuda muito. Obrigado por testar! 🙏

## Créditos

UniChat © cavalhero6(Doug) — Douglas S. Vieira

Projeto gratuito, feito para a comunidade. Se o UniChat te
ajudou e quiser apoiar, aceito Pix de qualquer valor
(opcional, sem obrigação nenhuma). Obrigado!
