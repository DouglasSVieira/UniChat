#!/bin/bash
# Liga/desliga o Tradutor 7DTD com a mesma tecla (Alt+Z).
# O Mint as vezes dispara o atalho duas vezes por tecla:
# o flock abaixo garante uma so execucao por vez.
# O tradutor lancado em background nao pode herdar o
# descritor do lock (fd 9), senao ele segura a trava para
# sempre e o proximo Alt+Z sai sem fazer nada. Por isso o
# lancamento fecha o fd 9 (9>&-) e solta a trava antes.
PID_FILE="$HOME/.config/tradutor_chat.pid"
LOCK_FILE="$HOME/.config/tradutor_toggle.lock"
exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    exit 0
fi
FECHOU=0
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
        kill "$PID" 2>/dev/null
        FECHOU=1
        sleep 1
    fi
    rm -f "$PID_FILE"
fi
# Fecha qualquer tradutor que tenha sobrado (orfao de uma
# abertura dupla anterior). Se sobrou algum, era para fechar.
if pgrep -f "tradutor_chat.py" > /dev/null; then
    pkill -f "tradutor_chat.py" 2>/dev/null
    pkill -f "trans -b -no-ansi" 2>/dev/null
    sleep 1
    exit 0
fi
# Se fechou alguma coisa, nao abre outro em seguida.
if [ "$FECHOU" = "1" ]; then
    exit 0
fi
# Solta a trava e fecha o fd antes de lancar, senao o filho
# herda o lock e trava os proximos Alt+Z.
flock -u 9
exec 9>&-
nohup python3 $HOME/tradutor-7dtd/tradutor_chat.py >/dev/null 2>&1 &
