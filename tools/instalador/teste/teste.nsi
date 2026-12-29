; Instalador da versao de teste: convive com o jogo normal, em pasta, atalhos, ajustes e desinstalador proprios. Montado por monta.py
Unicode true
Target amd64-unicode
!include MUI2.nsh
!include nsDialogs.nsh
!include LogicLib.nsh
!include FileFunc.nsh
!define NOME "Eckert Sim TESTE"
!define CHAVE "Software\Microsoft\Windows\CurrentVersion\Uninstall\EckertSimTeste"
Name "${NOME} ${VERSAO}"
OutFile "${SAIDA}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\Eckert Sim TESTE"
SetCompressor /SOLID lzma
SetCompressorDictSize 64
ShowInstDetails show
Var Jogo
Var Campo
Var Marca
Var Ajustes
!define MUI_WELCOMEPAGE_TEXT "Esta é uma versão de teste, para dirigir o Metalmoro MRX e correr online entre duas pessoas com este mesmo instalador.$\r$\n$\r$\nEla fica em uma pasta separada e não altera o Eckert Sim que você já tem. Os dois podem ser usados, um de cada vez.$\r$\n$\r$\nO jogo normal precisa estar instalado: este instalador copia dele os arquivos que faltam. Deixe 5 GB livres."
!define MUI_FINISHPAGE_RUN "$INSTDIR\EckertSim.exe"
!define MUI_FINISHPAGE_RUN_PARAMETERS "game"
!define MUI_FINISHPAGE_RUN_TEXT "Abrir o Eckert Sim TESTE"
!insertmacro MUI_PAGE_WELCOME
Page custom PagJogo SaiJogo
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "PortugueseBR"

Function .onInit
    StrCpy $INSTDIR "$LOCALAPPDATA\Programs\Eckert Sim TESTE"
    StrCpy $Ajustes ${BST_CHECKED}
    ReadRegStr $Jogo HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\{7C1B0E52-3A5E-4F0B-9E0D-ECE275130001}_is1" "InstallLocation"
    ${If} $Jogo == ""
        StrCpy $Jogo "$LOCALAPPDATA\Programs\Eckert Sim"
    ${EndIf}
    ${If} ${Silent}        ; /S /D nao serve aqui: a origem vem em /JOGO=pasta
        ${GetParameters} $0
        ${GetOptions} $0 "/JOGO=" $1
        ${IfNot} ${Errors}
            StrCpy $Jogo $1
        ${EndIf}
    ${EndIf}
FunctionEnd

Function PagJogo
    !insertmacro MUI_HEADER_TEXT "Onde está o seu Eckert Sim?" "Os arquivos são copiados de lá. Nada nessa pasta é alterado."
    nsDialogs::Create 1018
    Pop $0
    ${NSD_CreateLabel} 0 0 100% 24u "Pasta do jogo que você já tem. É a que contém a pasta $\"game$\"."
    Pop $0
    ${NSD_CreateDirRequest} 0 28u 76% 13u "$Jogo"
    Pop $Campo
    ${NSD_CreateBrowseButton} 78% 27u 22% 15u "Procurar..."
    Pop $0
    ${NSD_OnClick} $0 Procura
    ${NSD_CreateCheckbox} 0 54u 100% 12u "Começar com uma cópia dos meus ajustes, volante e setups"
    Pop $Marca
    ${NSD_SetState} $Marca $Ajustes
    ${NSD_CreateLabel} 0 76u 100% 30u "A versão de teste será instalada em:$\r$\n$INSTDIR"
    Pop $0
    nsDialogs::Show
FunctionEnd
Function Procura
    nsDialogs::SelectFolderDialog "Escolha a pasta do Eckert Sim" "$Jogo"
    Pop $0
    ${If} $0 != error
        ${NSD_SetText} $Campo $0
    ${EndIf}
FunctionEnd
Function SaiJogo
    ${NSD_GetText} $Campo $Jogo
    ${NSD_GetState} $Marca $Ajustes
    ${IfNot} ${FileExists} "$Jogo\game\pistas\taruma\*.glb"
        MessageBox MB_ICONEXCLAMATION "Não achei o Eckert Sim nessa pasta. Escolha a pasta que contém $\"game$\"."
        Abort
    ${EndIf}
FunctionEnd

Section
    SetOutPath "$INSTDIR"
    FileOpen $0 "$INSTDIR\em_uso.tmp" w
    FileClose $0
    Delete "$INSTDIR\em_uso.tmp"
    ClearErrors
    Delete "$INSTDIR\EckertSim.exe"
    ${If} ${Errors}
        MessageBox MB_ICONSTOP "Feche o Eckert Sim TESTE e abra o instalador de novo." /SD IDOK
        Abort
    ${EndIf}
    ; o que este teste traz pronto
    File /r "${ORIGEM}\*"
    InitPluginsDir
    File "/oname=$PLUGINSDIR\preparar.exe" "${PREPARAR}"
    File "/oname=$PLUGINSDIR\lista.txt" "${LISTA}"
    DetailPrint "Copiando pistas, carros e sons do jogo instalado. Leva alguns minutos..."
    nsExec::ExecToLog '"$PLUGINSDIR\preparar.exe" "$Jogo" "$INSTDIR" "$PLUGINSDIR\lista.txt"'
    Pop $0
    ${If} $0 != 0
        MessageBox MB_ICONSTOP "Faltaram arquivos: o jogo dessa pasta é de uma versão antiga ou foi modificado.$\r$\n$\r$\nBaixe o zip da 0.5.3 na página do projeto, extraia em outra pasta e aponte este instalador para ela. A lista está em:$\r$\n$INSTDIR\falta.txt" /SD IDOK
        SetErrorLevel 2
        Abort "Faltaram arquivos do jogo."
    ${EndIf}
    ${If} $Ajustes == ${BST_CHECKED}
        ${If} ${FileExists} "$Jogo\config\*.*"
        ${AndIfNot} ${FileExists} "$INSTDIR\config\*.*"
            CreateDirectory "$INSTDIR\config"
            CopyFiles /SILENT "$Jogo\config\*.*" "$INSTDIR\config"
        ${EndIf}
    ${EndIf}
    SetOutPath "$INSTDIR"
    CreateDirectory "$SMPROGRAMS\${NOME}"
    CreateShortcut "$SMPROGRAMS\${NOME}\${NOME}.lnk" "$INSTDIR\EckertSim.exe" "game"
    CreateShortcut "$SMPROGRAMS\${NOME}\Como correr online.lnk" "$INSTDIR\LEIA-ME.txt"
    CreateShortcut "$SMPROGRAMS\${NOME}\Desinstalar ${NOME}.lnk" "$INSTDIR\desinstalar.exe"
    CreateShortcut "$DESKTOP\${NOME}.lnk" "$INSTDIR\EckertSim.exe" "game"
    WriteUninstaller "$INSTDIR\desinstalar.exe"
    WriteRegStr HKCU "${CHAVE}" "DisplayName" "${NOME}"
    WriteRegStr HKCU "${CHAVE}" "DisplayVersion" "${VERSAO}"
    WriteRegStr HKCU "${CHAVE}" "DisplayIcon" "$INSTDIR\EckertSim.exe"
    WriteRegStr HKCU "${CHAVE}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKCU "${CHAVE}" "UninstallString" '"$INSTDIR\desinstalar.exe"'
    WriteRegDWORD HKCU "${CHAVE}" "NoModify" 1
    WriteRegDWORD HKCU "${CHAVE}" "NoRepair" 1
SectionEnd

; Apaga so o que e do teste, pelo nome; o jogo normal fica em outra pasta e nada aqui aponta para ela
Section Uninstall
    ClearErrors
    Delete "$INSTDIR\EckertSim.exe"
    ${If} ${Errors}
        MessageBox MB_ICONSTOP "Feche o Eckert Sim TESTE e tente de novo." /SD IDOK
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
    Delete "$INSTDIR\falta.txt"
    Delete "$INSTDIR\desinstalar.exe"
    RMDir "$INSTDIR"
    Delete "$SMPROGRAMS\${NOME}\${NOME}.lnk"
    Delete "$SMPROGRAMS\${NOME}\Como correr online.lnk"
    Delete "$SMPROGRAMS\${NOME}\Desinstalar ${NOME}.lnk"
    RMDir "$SMPROGRAMS\${NOME}"
    Delete "$DESKTOP\${NOME}.lnk"
    DeleteRegKey HKCU "${CHAVE}"
SectionEnd
