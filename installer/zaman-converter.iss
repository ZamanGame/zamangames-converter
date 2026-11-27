#define MyAppVersion "0.1.0"

[Setup]
AppName=Zaman Games Converter
AppVerName=Zaman Games Converter {#MyAppVersion}
AppPublisher=Sana Software
AppPublisherURL=https://zamangames.com
DefaultDirName={autopf}\ZamanGamesConverter
DefaultGroupName=Zaman Games Converter
OutputDir=..\dist
OutputBaseFilename=ZamanGamesConverter-Setup-{#MyAppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
PrivilegesRequired=lowest
SetupIconFile=..\assets\brand\icon.ico
UninstallDisplayIcon={app}\ZamanGamesConverter.exe
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "..\dist\ZamanGamesConverter\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\Zaman Games Converter"; Filename: "{app}\ZamanGamesConverter.exe"
Name: "{autodesktop}\Zaman Games Converter"; Filename: "{app}\ZamanGamesConverter.exe"

[Run]
Filename: "{app}\ZamanGamesConverter.exe"; Description: "Launch Zaman Games Converter"; Flags: nowait postinstall skipifsilent
