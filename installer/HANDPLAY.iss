#define AppName "HANDPLAY"
#define AppVersion "1.11.0"

[Setup]
AppId={{AA9C61F0-CE22-4807-9158-6B7F3884A431}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\HANDPLAY
DefaultGroupName=HANDPLAY
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\installer-output
OutputBaseFilename=HANDPLAY-Setup
Compression=lzma2/fast
SolidCompression=yes
UninstallDisplayIcon={app}\HANDPLAY.exe
WizardStyle=modern

[Files]
Source: "..\dist\eco\HANDPLAY\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\HANDPLAY"; Filename: "{app}\HANDPLAY.exe"
Name: "{group}\Uninstall HANDPLAY"; Filename: "{uninstallexe}"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Icons]
Name: "{autodesktop}\HANDPLAY"; Filename: "{app}\HANDPLAY.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\HANDPLAY.exe"; Description: "Launch HANDPLAY"; Flags: nowait postinstall skipifsilent
