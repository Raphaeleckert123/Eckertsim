; Instalador do Eckert Sim (Inno Setup 6). ISCC /DVersao=0.3 /DOrigem=<pasta extraida> /DSaida=<pasta> eckertsim.iss
; Instala so para o usuario, sem administrador: o jogo grava config e texturas preparadas na propria pasta.
[Setup]
AppId={{7C1B0E52-3A5E-4F0B-9E0D-ECE275130001}
AppName=Eckert Sim
AppVersion={#Versao}
AppPublisher=Eckert Sim
UsePreviousAppDir=yes
AppPublisherURL=https://github.com/Raphaeleckert123/Eckertsim
DefaultDirName={localappdata}\Programs\Eckert Sim
DefaultGroupName=Eckert Sim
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

[Icons]
Name: "{group}\Eckert Sim"; Filename: "{app}\EckertSim.exe"; Parameters: "game"; WorkingDir: "{app}"
Name: "{group}\Como jogar"; Filename: "{app}\LEIA-ME.txt"
Name: "{group}\Desinstalar Eckert Sim"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Eckert Sim"; Filename: "{app}\EckertSim.exe"; Parameters: "game"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\EckertSim.exe"; Parameters: "game"; WorkingDir: "{app}"; Description: "{cm:LaunchProgram,Eckert Sim}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; so as texturas que o jogo preparou; a pasta config fica com os ajustes do jogador
Type: files; Name: "{app}\game\textures\*.bc1"
Type: files; Name: "{app}\game\textures\*.bc3"
Type: files; Name: "{app}\game\textures\*.bc5"
Type: files; Name: "{app}\game\arvores\*.bc1"
Type: files; Name: "{app}\game\arvores\*.bc3"
Type: files; Name: "{app}\game\arvores\*.bc5"
