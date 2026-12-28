; Instalador do Eckert Sim (Inno Setup 6). ISCC /DVersao=0.3 /DOrigem=<pasta extraida> /DSaida=<pasta> eckertsim.iss
; Instala so para o usuario, sem administrador: o jogo grava config e texturas preparadas na propria pasta.
; /DBeta=1: pasta, atalhos, ajustes e desinstalador proprios, ao lado do jogo normal
#ifdef Beta
  #define Nome "Eckert Sim BETA"
  #define Id "{{7C1B0E52-3A5E-4F0B-9E0D-ECE275130002}"
#else
  #define Nome "Eckert Sim"
  #define Id "{{7C1B0E52-3A5E-4F0B-9E0D-ECE275130001}"
#endif
[Setup]
AppId={#Id}
AppName={#Nome}
AppVersion={#Versao}
AppPublisher=Eckert Sim
UsePreviousAppDir=yes
AppPublisherURL=https://github.com/Raphaeleckert123/Eckertsim
DefaultDirName={localappdata}\Programs\{#Nome}
DefaultGroupName={#Nome}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile={#Origem}\LICENSE
OutputDir={#Saida}
OutputBaseFilename=EckertSim-{#Versao}-instalador
Compression=lzma2/fast
SolidCompression=no
WizardStyle=modern
UninstallDisplayIcon={app}\EckertSim.exe

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#Origem}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

#ifdef Beta
; primeira vez: comeca com uma copia dos ajustes, volante e setups do jogo normal, que nao muda
Source: "{localappdata}\Programs\Eckert Sim\config\*"; DestDir: "{app}\config"; Flags: external skipifsourcedoesntexist onlyifdoesntexist recursesubdirs createallsubdirs uninsneveruninstall; Check: SemAjustes

; a 0.6-beta usava outro instalador na mesma pasta: sai so o desinstalador antigo
[InstallDelete]
Type: files; Name: "{app}\desinstalar.exe"
Type: files; Name: "{app}\LEIA-ME.txt"
Type: files; Name: "{group}\Como correr online.lnk"
Type: files; Name: "{group}\Desinstalar Eckert Sim BETA.lnk"

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\EckertSimBeta"; Flags: deletekey

[Code]
var Tinha: Integer;
function SemAjustes: Boolean;
begin
  if Tinha = 0 then if DirExists(ExpandConstant('{app}\config')) then Tinha := 1 else Tinha := 2;
  Result := Tinha = 2;
end;
#endif

[Icons]
Name: "{group}\{#Nome}"; Filename: "{app}\EckertSim.exe"; Parameters: "game"; WorkingDir: "{app}"
Name: "{group}\Como jogar"; Filename: "{app}\LEIA-ME.txt"
Name: "{group}\Desinstalar {#Nome}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#Nome}"; Filename: "{app}\EckertSim.exe"; Parameters: "game"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\EckertSim.exe"; Parameters: "game"; WorkingDir: "{app}"; Description: "{cm:LaunchProgram,{#Nome}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; so as texturas que o jogo preparou; a pasta config fica com os ajustes do jogador
Type: files; Name: "{app}\game\textures\*.bc1"
Type: files; Name: "{app}\game\textures\*.bc3"
Type: files; Name: "{app}\game\textures\*.bc5"
Type: files; Name: "{app}\game\arvores\*.bc1"
Type: files; Name: "{app}\game\arvores\*.bc3"
Type: files; Name: "{app}\game\arvores\*.bc5"
