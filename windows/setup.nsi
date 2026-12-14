Unicode true
!include "LogicLib.nsh"
!include "x64.nsh"
!include "FileFunc.nsh"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\TrilingualPdfMemo"
Name "三語詞彙表"
Caption "三語詞彙表 · Windows 離線版"
OutFile "..\dist\TrilingualMemo-Setup-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\TrilingualPdfMemo"
RequestExecutionLevel user
Icon "..\dist\Book.ico"
UninstallIcon "..\dist\Book.ico"
SetCompress off
ShowInstDetails nevershow
ShowUninstDetails nevershow
AutoCloseWindow true
VIProductVersion "1.0.0.0"
VIAddVersionKey "ProductName" "Trilingual PDF Memo"
VIAddVersionKey "FileDescription" "三語詞彙表 Windows 離線安裝版"
VIAddVersionKey "FileVersion" "1.0.0"
VIAddVersionKey "LegalCopyright" "Trilingual PDF Memo contributors"
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
LoadLanguageFile "${NSISDIR}\Contrib\Language files\TradChinese.nlf"

Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "請使用 64 位元 Windows 10 或 11。"
    Abort
  ${EndIf}
  SetRegView 64
  ReadRegDWORD $0 HKLM "Software\Microsoft\NET Framework Setup\NDP\v4\Full" "Release"
  ${If} $0 < 528040
    MessageBox MB_ICONSTOP "需要 .NET Framework 4.8，請先透過 Windows Update 更新系統。"
    Abort
  ${EndIf}
FunctionEnd

Section
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  FindWindow $0 "" "三語詞彙表 · Trilingual PDF Memo"
  ${If} $0 != 0
    MessageBox MB_ICONEXCLAMATION "請先從系統匣退出三語詞彙表，再執行安裝。"
    Abort
  ${EndIf}
  File "..\dist\TrilingualMemo.exe"
  File "..\README.md"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  ${GetParameters} $1
  ClearErrors
  ${GetOptions} $1 "/EXTRACTONLY" $2
  ${IfNot} ${Errors}
    Return
  ${EndIf}
  CreateShortcut "$DESKTOP\三語詞彙表.lnk" "$INSTDIR\TrilingualMemo.exe"
  CreateShortcut "$SMPROGRAMS\三語詞彙表.lnk" "$INSTDIR\TrilingualMemo.exe"
  WriteRegStr HKCU "${KEY}" "DisplayName" "三語詞彙表 · Trilingual PDF Memo"
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "1.0.0"
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\TrilingualMemo.exe"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "${KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${KEY}" "URLInfoAbout" "https://github.com/later0978-sys/trilingual-pdf-memo"
  WriteRegDWORD HKCU "${KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
  IfSilent +2
  Exec '"$INSTDIR\TrilingualMemo.exe"'
SectionEnd

Section "Uninstall"
  SetShellVarContext current
  SetRegView 64
  FindWindow $0 "" "三語詞彙表 · Trilingual PDF Memo"
  ${If} $0 != 0
    MessageBox MB_ICONEXCLAMATION "請先從系統匣退出三語詞彙表，再解除安裝。"
    Abort
  ${EndIf}
  Delete "$INSTDIR\TrilingualMemo.exe"
  Delete "$INSTDIR\README.md"
  Delete "$INSTDIR\Uninstall.exe"
  ReadRegStr $0 HKCU "${KEY}" "InstallLocation"
  ${If} $0 == $INSTDIR
    Delete "$DESKTOP\三語詞彙表.lnk"
    Delete "$SMPROGRAMS\三語詞彙表.lnk"
    DeleteRegKey HKCU "${KEY}"
  ${EndIf}
  RMDir "$INSTDIR"
SectionEnd
