@echo off
setlocal
set "APP=%ProgramFiles%\Blender Foundation\Blender 4.5\blender.exe"
if not exist "%APP%" (
  echo Open Pingdu_Campus.blend in Blender 4.5 LTS or adjust the Blender path in this file.
  pause
  exit /b 1
)
"%APP%" --disable-autoexec "%~dp0Pingdu_Campus.blend"
