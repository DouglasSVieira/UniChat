@echo off
rem UniChat - gerar o UniChat.exe no Windows (um clique depois)
rem Precisa: Python 3.12 instalado e a pasta "tesseract" ao lado
rem (tesseract.exe + DLLs + tessdata\eng.traineddata, da
rem instalacao oficial do Tesseract-OCR).
setlocal
cd /d %~dp0
pip install -r requirements-windows.txt pyinstaller || goto :erro
python testes_unichat.py || goto :erro
if not exist tesseract\tesseract.exe (
  echo Falta a pasta tesseract\ com o Tesseract-OCR pra embutir.
  goto :erro
)
pyinstaller --noconfirm --clean --onefile --noconsole ^
  --name UniChat ^
  --icon assets\unichat.ico ^
  --add-data "tesseract;tesseract" ^
  --collect-all ctranslate2 ^
  --collect-all sentencepiece ^
  tradutor_chat.py || goto :erro
echo.
echo Pronto: dist\UniChat.exe
pause
exit /b 0
:erro
echo.
echo Deu erro na geracao. Veja a mensagem acima.
pause
exit /b 1
