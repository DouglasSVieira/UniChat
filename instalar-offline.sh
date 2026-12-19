#!/bin/bash
# UniChat v20 - instala a traducao OFFLINE (uma vez so).
# Baixa: motor leve (ctranslate2 + sentencepiece) e os dois
# modelos Argos PT<->EN (161 MB no total). Depois disso o
# UniChat traduz sem internet. Se ja tiver, nao baixa de novo.
set -e
echo "== Motor leve (ctranslate2 + sentencepiece) =="
python3 -c "import ctranslate2, sentencepiece" 2>/dev/null \
  || pip install --user ctranslate2 sentencepiece \
  || pip install --user --break-system-packages ctranslate2 sentencepiece
DEST="$HOME/.local/share/argos-translate/packages"
mkdir -p "$DEST"
for par in en_pt pt_en; do
  if ls -d "$DEST"/translate-$par* >/dev/null 2>&1; then
    echo "Modelo $par ja instalado, pulando."
  else
    echo "Baixando modelo $par (~80 MB)..."
    tmp=$(mktemp -d)
    wget -q --show-progress -O "$tmp/modelo.zip" \
      "https://argos-net.com/v1/translate-${par}-1_9.argosmodel"
    unzip -q "$tmp/modelo.zip" -d "$DEST"
    rm -rf "$tmp"
  fi
done
echo "== OCR nas linguas do chat (espanhol, frances, alemao, italiano, russo, chines) =="
TD="$HOME/.local/share/tessdata"
mkdir -p "$TD"
for l in eng spa fra deu ita rus chi_sim; do
  if [ ! -f "$TD/$l.traineddata" ]; then
    wget -q -O "$TD/$l.traineddata" \
      "https://github.com/tesseract-ocr/tessdata_fast/raw/main/$l.traineddata" \
      || echo "  (nao consegui $l, segue sem ele)"
  fi
done
echo "Pronto! Abre o UniChat: ele avisa 'Traducao OFFLINE pronta'."
