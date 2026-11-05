@echo off
setlocal

set "CURRENT_DIR=%~dp0"
set "OSSUTIL=%CURRENT_DIR%ossutil64.exe"
set "BUILD_DIR=%TEMP%\notes-hugo-build-%RANDOM%-%RANDOM%"
set "PYTHON_ENV=%TEMP%\notes-python-env-%RANDOM%-%RANDOM%"
set "RESULT=1"

if not exist "%OSSUTIL%" (
  echo ossutil64.exe not exist
  exit /b 1
)

where hugo >nul 2>nul
if errorlevel 1 (
  echo hugo not found in PATH
  exit /b 1
)

where python >nul 2>nul
if errorlevel 1 (
  echo python not found in PATH
  exit /b 1
)

if not defined endpoint (
  echo endpoint is not set
  exit /b 1
)
if not defined accesskeyid (
  echo accesskeyid is not set
  exit /b 1
)
if not defined accesskeysecret (
  echo accesskeysecret is not set
  exit /b 1
)

python -m venv "%PYTHON_ENV%"
if errorlevel 1 (
  echo Could not create temporary Python virtual environment
  goto cleanup
)

"%PYTHON_ENV%\Scripts\python.exe" -m pip install fonttools brotli
if errorlevel 1 (
  echo Could not install font subset dependencies
  goto cleanup
)

mkdir "%BUILD_DIR%" >nul 2>nul
if errorlevel 1 (
  echo Could not create temporary build directory
  goto cleanup
)

pushd "%CURRENT_DIR%.."
if errorlevel 1 (
  echo Could not enter project directory
  goto cleanup
)

echo Building production site into a temporary directory
hugo --environment=production --minify --destination "%BUILD_DIR%"
if errorlevel 1 (
  goto build_failed
)

"%PYTHON_ENV%\Scripts\python.exe" build\generate_font_text.py --input-dir "%BUILD_DIR%" --output "%BUILD_DIR%\font_text.txt"
if errorlevel 1 (
  goto font_build_failed
)

if not exist "%BUILD_DIR%\fonts" mkdir "%BUILD_DIR%\fonts"
"%PYTHON_ENV%\Scripts\pyftsubset.exe" themes\maupassant\static\fonts\HYShuFang_65W.woff2 ^
  --output-file="%BUILD_DIR%\fonts\HYShuFang_65W.subset.woff2" ^
  --flavor=woff2 ^
  --text-file="%BUILD_DIR%\font_text.txt" ^
  --layout-features="*" ^
  --notdef-glyph ^
  --notdef-outline ^
  --recommended-glyphs
if errorlevel 1 (
  goto font_build_failed
)
del /q "%BUILD_DIR%\font_text.txt"
if errorlevel 1 (
  goto font_build_failed
)
popd

"%OSSUTIL%" sync -f --update --delete "%BUILD_DIR%" oss://binlin-notes/ -e "%endpoint%" -i "%accesskeyid%" -k "%accesskeysecret%"
if errorlevel 1 (
  echo Remote sync failed; metadata update was not started
  goto cleanup
)

"%OSSUTIL%" set-meta oss://binlin-notes/ Cache-Control:max-age=315360000000 -u -r -f -e "%endpoint%" -i "%accesskeyid%" -k "%accesskeysecret%"
if errorlevel 1 (
  echo Remote metadata update failed
  goto cleanup
)

set "RESULT=0"
goto cleanup

:build_failed
echo Hugo build failed; remote sync was not started
popd
goto cleanup

:font_build_failed
echo Font text generation or subsetting failed; remote sync was not started
popd

:cleanup
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
if exist "%PYTHON_ENV%" rmdir /s /q "%PYTHON_ENV%"
exit /b %RESULT%
