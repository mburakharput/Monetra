#ifndef AppVersion
#define AppVersion "0.14.0"
#endif
[Setup]
AppId=Monetra.Desktop
AppName=Monetra
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\Monetra
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=dist
OutputBaseFilename=Monetra-{#AppVersion}-Setup-x64
SetupIconFile=monetra\assets\Monetra.ico
UninstallDisplayIcon={app}\Monetra.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
[Languages]
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
[Files]
Source: "dist\Monetra\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{userprograms}\Monetra"; Filename: "{app}\Monetra.exe"
[Run]
Filename: "{app}\Monetra.exe"; Description: "Monetra"; Flags: nowait postinstall skipifsilent
