#!/bin/bash
# Gera o launcher unico do Linux e o pacote do app.
# A pessoa baixa so o UniChat-Launcher-Linux; o resto o
# launcher baixa da release do GitHub.
set -e
cd "$(dirname "$0")"
python3 testes_unichat.py
python3 -m pip install --user pyinstaller ctranslate2 sentencepiece Pillow
python3 -m PyInstaller --noconfirm --clean --onefile --noconsole \
  --name UniChat --collect-all ctranslate2 \
  --collect-all sentencepiece tradutor_chat.py
python3 -m PyInstaller --noconfirm --clean --onefile --noconsole \
  --name UniChat-Launcher-Linux unichat_launcher.py
mkdir -p pacote dist-final
cp dist/UniChat pacote/
cp README.md BUGS-E-PROBLEMAS.md pacote/ || true
(cd pacote && zip -r ../dist-final/unichat-app-linux.zip .)
cp dist/UniChat-Launcher-Linux dist-final/
ls -lh dist-final
