@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $dest=Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) 'wadan'; $src=(Get-Location).Path; if(!(Test-Path -LiteralPath (Join-Path $src 'Wadan.html'))){throw 'Extract the entire ZIP before installation.'}; foreach($folder in @($dest,(Join-Path $dest 'Songs'),(Join-Path $dest 'Projects'))){[void][IO.Directory]::CreateDirectory($folder)}; foreach($file in @('Wadan.html','Readme.txt','Songs/Teri Roshni - Instrumental.mp3','Projects/Wadan-Hindustani.json')){$out=Join-Path $dest $file; if(!(Test-Path -LiteralPath $out)){Copy-Item -LiteralPath (Join-Path $src $file) -Destination $out} elseif($file -eq 'Wadan.html' -and (Get-FileHash -LiteralPath $out).Hash -ne (Get-FileHash -LiteralPath (Join-Path $src $file)).Hash){throw 'Different Wadan.html already exists. Rename it to keep a backup and run again.'}}; Start-Process -FilePath (Join-Path $dest 'Wadan.html')"
if errorlevel 1 pause
