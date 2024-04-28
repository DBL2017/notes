@echo off
setlocal EnableDelayedExpansion

SET CURRENT_DIR=%~dp0
SET OSSUTIL=%CURRENT_DIR%ossutil64.exe

IF exist %OSSUTIL% (
  echo ossutil64.exe prepared
) ELSE (
  echo ossutil64.exe not exist
  exit /b 1
)
SET PUBLIC_DIR="%CURRENT_DIR%/../public"
IF exist %PUBLIC_DIR% (
  DEL /S /Q %PUBLIC_DIR%
)
cd %CURRENT_DIR%/.. 
if errorlevel 1 (
    echo %cd%  
    exit /b 2
) 
dir 
echo hugo --environment=production --minify
hugo --environment=production --minify

echo %endpoint%
echo %accesskeyid%
echo %accesskeysecret%

%OSSUTIL% sync -f --update  --delete %PUBLIC_DIR% oss://binlin-notes/ -e %endpoint% -i %accesskeyid% -k %accesskeysecret%
%OSSUTIL% set-meta oss://binlin-notes/ Cache-Control:max-age=315360000000 -u -r -f -e %endpoint% -i %accesskeyid% -k %accesskeysecret%
exit /b 0