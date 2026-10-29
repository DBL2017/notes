@echo off
setlocal

set "CURRENT_DIR=%~dp0"
set "OSSUTIL=%CURRENT_DIR%ossutil64.exe"
set "BUILD_DIR=%TEMP%\notes-hugo-build-%RANDOM%-%RANDOM%"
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

mkdir "%BUILD_DIR%" >nul 2>nul
if errorlevel 1 (
  echo Could not create temporary build directory
  exit /b 1
)

pushd "%CURRENT_DIR%.."
if errorlevel 1 (
  echo Could not enter project directory
  goto cleanup
)

echo Building production site into a temporary directory
hugo --environment=production --minify --destination "%BUILD_DIR%"
if errorlevel 1 (
  echo Hugo build failed; remote sync was not started
  popd
  goto cleanup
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

:cleanup
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
exit /b %RESULT%