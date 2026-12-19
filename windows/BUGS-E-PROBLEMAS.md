# UniChat — bugs e problemas conhecidos

Página de ajuda do UniChat v1.2. Se o seu problema não
estiver aqui, abra uma Issue no GitHub contando o jogo,
o que aconteceu e, se der, um print ou vídeo curto.

## Não traduz nada

- Confira se clicou em **Detectar** e selecionou a área
  certa do chat, depois em **Iniciar**.
- O jogo precisa estar em **janela sem borda**. Em tela
  cheia exclusiva o tradutor não enxerga o chat.
- Se o chat do jogo estiver fechado/minimizado, ele fica
  em "Aguardando chat..." — é o comportamento certo.

## Aparece um pouco de lixo quando minimizo o chat

Conhecido, principalmente no 7 Days to Die: o jogo mantém
as conversas visíveis por um tempo depois de minimizar, e
o tradutor lê esse resto. Ele limpa sozinho em poucos
segundos. Com o chat aberto, traduz sem lixo.

## Linha de mod/cargo não traduziu

Texto muito colorido pode confundir a leitura. O UniChat
faz uma segunda leitura automática nesses casos. Se ainda
assim falhar, tente selecionar uma área um pouco maior.

## "Modelo offline não encontrado"

A tradução offline ainda não foi instalada. Rode uma vez:

```
bash ~/tradutor-7dtd/instalar-offline.sh
```

Sem ela, o UniChat usa a internet e funciona com conexão.

## Ficou lento com o tempo de sessão

Corrigido nas versões de teste: hoje ele compara só as
linhas recentes. Se ainda sentir lentidão, feche e abra
de novo e conte na Issue quanto tempo de sessão tinha.

## Mensagem repetida não traduziu de novo

É o filtro anti-repetição: a mesma frase dita de novo
(ou frase muito parecida) pode ser barrada pra não
duplicar a tela. Limitação conhecida da v1.0.

## Windows

- **Aviso azul ao abrir (SmartScreen):** programa novo e
  sem assinatura paga. **Mais informações** >
  **Executar assim mesmo**.
- **Primeira abertura demorada:** ele está baixando a
  tradução offline (~161 MB, uma vez só). Enquanto baixa,
  traduz pela internet.
- **Voz pra texto:** por enquanto só no Linux. No Windows
  o botão avisa e você escreve na caixinha.
- **Jogo em tela cheia exclusiva:** use **janela sem
  borda** no jogo, senão o UniChat não fica por cima nem
  lê o chat.
- **Enviar pro jogo não digitou:** clique no jogo, escolha
  a tecla de chat na mão (7 Days = T, CS = Y) e envie de
  novo. Alguns jogos rodando como administrador exigem o
  UniChat também como administrador pra aceitar a tecla.

## Achou um erro?

Abra uma Issue no GitHub com: jogo, o que você fez,
o que aconteceu e print/vídeo se der. Sem e-mail pessoal.
