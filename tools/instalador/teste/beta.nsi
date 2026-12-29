; Instalador completo da beta: tem o jogo inteiro e nao precisa do Eckert Sim instalado. Pasta, atalhos, ajustes e desinstalador proprios. Montado por beta.py
Unicode true
Target amd64-unicode
!include MUI2.nsh
!include LogicLib.nsh
!include FileFunc.nsh
!include nsDialogs.nsh
!define NOME "Eckert Sim BETA"
!define CHAVES "Software\Microsoft\Windows\CurrentVersion\Uninstall"
Name "${NOME} ${VERSAO}"
OutFile "${SAIDA}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\Eckert Sim BETA"
SetCompressor lzma
Var Ajustes
Var Marca
Var Antes
Var Teste
!define MUI_WELCOMEPAGE_TEXT "Esta é a versão ${VERSAO}, completa, com cinco carros novos, campeonatos gaúchos com carros diferentes, boxes e pit stop.$\r$\n$\r$\nEla fica em uma pasta separada e não altera o Eckert Sim que você já tem. Se houver um Eckert Sim TESTE, a beta fica no lugar dele e guarda os ajustes.$\r$\n$\r$\nPara correr online, todos precisam desta mesma beta. Deixe 5 GB livres."
!define MUI_FINISHPAGE_RUN "$INSTDIR\EckertSim.exe"
!define MUI_FINISHPAGE_RUN_PARAMETERS "game"
!define MUI_FINISHPAGE_RUN_TEXT "Abrir o Eckert Sim BETA"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "${ORIGEM}/LICENSE"
Page custom PagAjustes SaiAjustes
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "PortugueseBR"

Function .onInit
    StrCpy $INSTDIR "$LOCALAPPDATA\Programs\Eckert Sim BETA"
    StrCpy $Ajustes ${BST_CHECKED}
    StrCpy $Teste ""
    ReadRegStr $0 HKCU "${CHAVES}\EckertSimTeste" "InstallLocation"
    ${If} $0 == "$LOCALAPPDATA\Programs\Eckert Sim TESTE"
    ${AndIf} ${FileExists} "$0\desinstalar.exe"
        StrCpy $Teste $0
    ${EndIf}
    ; de onde vem a copia dos ajustes: o teste, se houver, ou o jogo normal
    StrCpy $Antes $Teste
    ${If} $Antes == ""
        ReadRegStr $Antes HKCU "${CHAVES}\{7C1B0E52-3A5E-4F0B-9E0D-ECE275130001}_is1" "InstallLocation"
        ${If} $Antes == ""
            StrCpy $Antes "$LOCALAPPDATA\Programs\Eckert Sim"
        ${EndIf}
    ${EndIf}
FunctionEnd

Function PagAjustes
    ${IfNot} ${FileExists} "$Antes\config\*.*"
        Abort
    ${EndIf}
    ${If} ${FileExists} "$INSTDIR\config\*.*"
        Abort
    ${EndIf}
    !insertmacro MUI_HEADER_TEXT "Seus ajustes" "A beta guarda os próprios ajustes, sem mexer nos do jogo normal."
    nsDialogs::Create 1018
    Pop $0
    ${NSD_CreateCheckbox} 0 6u 100% 12u "Começar com uma cópia dos meus ajustes, volante e setups"
    Pop $Marca
    ${NSD_SetState} $Marca $Ajustes
    ${NSD_CreateLabel} 0 28u 100% 30u "A cópia vem de:$\r$\n$Antes"
    Pop $0
    nsDialogs::Show
FunctionEnd
Function SaiAjustes
    ${NSD_GetState} $Marca $Ajustes
FunctionEnd

Section
    ClearErrors
    Delete "$INSTDIR\EckertSim.exe"
    ${If} ${Errors}
        MessageBox MB_ICONSTOP "Feche o Eckert Sim BETA e abra o instalador de novo." /SD IDOK
        SetErrorLevel 2
        Abort
    ${EndIf}
    ; as pastas do jogo mudaram na 0.6.1: sai a copia antiga inteira, os ajustes ficam em config
    RMDir /r "$INSTDIR\game"
    RMDir /r "$INSTDIR\engine"
    SetOutPath "$INSTDIR"
    SetOverwrite on
    File /r "${ORIGEM}/*"
    ${If} ${Errors}
        SetErrorLevel 2
        Abort "Não consegui gravar os arquivos. Confira o espaço em disco."
    ${EndIf}
    ${If} $Ajustes == ${BST_CHECKED}
        ${If} ${FileExists} "$Antes\config\*.*"
        ${AndIfNot} ${FileExists} "$INSTDIR\config\*.*"
            CreateDirectory "$INSTDIR\config"
            CopyFiles /SILENT "$Antes\config\*.*" "$INSTDIR\config"
        ${EndIf}
    ${EndIf}
    CreateDirectory "$SMPROGRAMS\${NOME}"
    CreateShortcut "$SMPROGRAMS\${NOME}\${NOME}.lnk" "$INSTDIR\EckertSim.exe" "game"
    CreateShortcut "$SMPROGRAMS\${NOME}\Como correr online.lnk" "$INSTDIR\LEIA-ME.txt"
    CreateShortcut "$SMPROGRAMS\${NOME}\Desinstalar ${NOME}.lnk" "$INSTDIR\desinstalar.exe"
    CreateShortcut "$DESKTOP\${NOME}.lnk" "$INSTDIR\EckertSim.exe" "game"
    WriteUninstaller "$INSTDIR\desinstalar.exe"
    WriteRegStr HKCU "${CHAVES}\EckertSimBeta" "DisplayName" "${NOME}"
    WriteRegStr HKCU "${CHAVES}\EckertSimBeta" "DisplayVersion" "${VERSAO}"
    WriteRegStr HKCU "${CHAVES}\EckertSimBeta" "DisplayIcon" "$INSTDIR\EckertSim.exe"
    WriteRegStr HKCU "${CHAVES}\EckertSimBeta" "InstallLocation" "$INSTDIR"
    WriteRegStr HKCU "${CHAVES}\EckertSimBeta" "UninstallString" '"$INSTDIR\desinstalar.exe"'
    WriteRegDWORD HKCU "${CHAVES}\EckertSimBeta" "NoModify" 1
    WriteRegDWORD HKCU "${CHAVES}\EckertSimBeta" "NoRepair" 1
    ; o teste sai so depois de a beta estar completa e com os ajustes; sem a copia dos ajustes, ele fica
    ${If} $Teste != ""
    ${AndIf} ${FileExists} "$INSTDIR\config\*.*"
        DetailPrint "Removendo o Eckert Sim TESTE..."
        ClearErrors
        ExecWait '"$Teste\desinstalar.exe" /S _?=$Teste'
        ${IfNot} ${FileExists} "$Teste\EckertSim.exe"
            Delete "$Teste\desinstalar.exe"
            RMDir "$Teste"
        ${EndIf}
    ${EndIf}
SectionEnd

Section Uninstall
    ClearErrors
    Delete "$INSTDIR\EckertSim.exe"
    ${If} ${Errors}
        MessageBox MB_ICONSTOP "Feche o Eckert Sim BETA e tente de novo." /SD IDOK
        Abort
    ${EndIf}
    RMDir /r "$INSTDIR\game"
    RMDir /r "$INSTDIR\engine"
    RMDir /r "$INSTDIR\build"
    RMDir /r "$INSTDIR\config"
    Delete "$INSTDIR\EckertServidor.exe"
    Delete "$INSTDIR\LICENSE"
    Delete "$INSTDIR\TERCEIROS.md"
    Delete "$INSTDIR\LEIA-ME.txt"
    Delete "$INSTDIR\desinstalar.exe"
    RMDir "$INSTDIR"
    Delete "$SMPROGRAMS\${NOME}\${NOME}.lnk"
    Delete "$SMPROGRAMS\${NOME}\Como correr online.lnk"
    Delete "$SMPROGRAMS\${NOME}\Desinstalar ${NOME}.lnk"
    RMDir "$SMPROGRAMS\${NOME}"
    Delete "$DESKTOP\${NOME}.lnk"
    DeleteRegKey HKCU "${CHAVES}\EckertSimBeta"
SectionEnd
