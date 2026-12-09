; Inno Setup script. Run build.bat first so dist\Switchboard.exe exists.
; AppVersion comes from the root VERSION file (build.bat and CI pass /DAppVersion=...).
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppName=Switchboard
AppPublisher=Switchboard
AppPublisherURL=https://github.com/m3lloo/switchboard
AppVersion={#AppVersion}
DefaultDirName={autopf}\Switchboard
DefaultGroupName=Switchboard
OutputDir=..\installer-output
OutputBaseFilename=Switchboard-Setup
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64compatible
Compression=lzma
SolidCompression=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Files]
Source: "..\dist\Switchboard.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Switchboard"; Filename: "{app}\Switchboard.exe"
Name: "{autodesktop}\Switchboard"; Filename: "{app}\Switchboard.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Switchboard.exe"; Description: "Launch Switchboard"; Flags: nowait postinstall skipifsilent shellexec
