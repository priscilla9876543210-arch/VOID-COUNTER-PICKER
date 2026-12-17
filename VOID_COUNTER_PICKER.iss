# VØID COUNTER PICKER installer
#define MyAppName "VØID COUNTER PICKER"
#define MyAppVersion "0.4.0"
#define MyAppPublisher "VØID"
#define MyAppExeName "VOID Counter Picker.exe"

[Setup]
AppId={{A7A2C0D4-2A31-4A7B-AF31-VOIDCOUNTERPICKER}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\VOID Counter Picker
DefaultGroupName={#MyAppName}
OutputDir=installer_output
OutputBaseFilename=VOID_Counter_Picker_Setup_0.2.0
SetupIconFile=assets\void_icon.ico
WizardImageFile=assets\void_installer_background.png
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Tasks]
Name: "desktopicon"; Description: "Desktop-Verknüpfung erstellen"; GroupDescription: "Zusätzliche Symbole:"

[Files]
Source: "dist\VOID Counter Picker\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "VØID COUNTER PICKER starten"; Flags: nowait postinstall skipifsilent
