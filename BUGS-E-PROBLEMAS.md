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

Os modelos da sua língua ainda não baixaram. Abra o
launcher e clique em **Instalar**/**Atualizar**: ele baixa
só os modelos da língua que você usa, com o tamanho
avisado. Enquanto baixa, o UniChat traduz pela internet.

## Ficou lento com o tempo de sessão

Corrigido nas versões de teste: hoje ele compara só as
linhas recentes. Se ainda sentir lentidão, feche e abra
de novo e conte na Issue quanto tempo de sessão tinha.

## Mensagem repetida não traduziu de novo

É o filtro anti-repetição: a mesma frase dita de novo
(ou frase muito parecida) pode ser barrada pra não
duplicar a tela. Limitação conhecida da v1.0.

## Windows (beta)

A versão Windows está em **beta de teste**: ela ainda não
foi testada em PCs Windows de verdade com jogos diferentes.
Se algo quebrar, conte na Issue a versão do Windows, o
jogo, o passo onde quebrou e um print, se der.

## Launcher não instala / não atualiza

- Confira a internet: o launcher baixa o UniChat das
  releases do GitHub e os modelos da sua língua uma vez.
- Se a atualização der problema, use **Voltar versão** no
  launcher: a versão anterior fica guardada.
- Desinstalar pelo launcher remove o programa; modelos,
  configurações e histórico só saem se você confirmar.

## A interface não está toda na minha língua

Os textos principais (launcher, botões, menus) estão nas
8 línguas. Alguns avisos antigos do registro ainda podem
aparecer em português nesta versão.

## Achou um erro?

Abra uma Issue no GitHub com: jogo, o que você fez,
o que aconteceu e print/vídeo se der. Sem e-mail pessoal.
