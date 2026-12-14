@echo off
setlocal
cd /d "%~dp0.."
set "CSC=%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if not defined MAKENSIS set "MAKENSIS=makensis.exe"
if not defined PYTHON set "PYTHON=.venv\Scripts\python.exe"
if not exist dist mkdir dist
"%PYTHON%" build.py || exit /b 1
"%PYTHON%" windows\pack.py || exit /b 1
"%CSC%" /nologo /out:dist\Icon.exe windows\Icon.cs || exit /b 1
dist\Icon.exe || exit /b 1
"%CSC%" /nologo /target:winexe /optimize+ /codepage:65001 /platform:x64 /reference:System.IO.Compression.dll /win32icon:dist\Book.ico /resource:dist\book.zip,book.zip /out:dist\TrilingualMemo.exe windows\Reader.cs || exit /b 1
"%MAKENSIS%" /INPUTCHARSET UTF8 windows\setup.nsi || exit /b 1
