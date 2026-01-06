@echo off
REM Script para empacotar o app em um único .exe usando PyInstaller
REM Requisitos: ter Python e PyInstaller instalados no sistema (pip install pyinstaller)

SET APP=main.py
SET ICON=templates\icon.ico
SET NAME=Gerador_SESA

REM Gera o ícone a partir do logo (caso não exista)
python tools\generate_icon.py || echo "Falha ao gerar ícone (verifique Pillow e templates/image.png)"

REM --onefile cria executável único; --windowed evita abrir terminal
pyinstaller --noconfirm --onefile --windowed --name %NAME% --icon %ICON% --add-data "templates;templates" --add-data "config_gerador_sesa.json;." %APP%

if %ERRORLEVEL% NEQ 0 (
  echo PyInstaller retornou erro.
  pause
  exit /b %ERRORLEVEL%
)

echo Build finalizado. O executável estará em dist\%NAME%.exe
pause
