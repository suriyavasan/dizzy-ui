; The installer of Dizzy Studio for Windows. build.py runs it. It installs for one person and needs no administrator.
[Setup]
AppId={{7C0B9B0E-53C1-4B0B-9E0C-4D1A6A0D1220}
AppName=Dizzy Studio
AppVersion={#Version}
AppVerName=Dizzy Studio 1.1 Alpha
AppPublisher=Dizzy AI
AppPublisherURL=https://github.com/suriyavasan/dizzy-ui
DefaultDirName={localappdata}\Programs\Dizzy Studio
DisableProgramGroupPage=yes
DisableDirPage=auto
DisableWelcomePage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
Compression=lzma2/max
SolidCompression=yes
LZMAUseSeparateProcess=yes
OutputDir=build
OutputBaseFilename=Dizzy-Studio-{#Version}-alpha-windows
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\Dizzy Studio.exe
UninstallDisplayName=Dizzy Studio
WizardStyle=modern
CloseApplications=yes

[Tasks]
Name: desktopicon; Description: "Put Dizzy Studio on the desktop"

[InstallDelete]
Type: filesandordirs; Name: "{app}\resources"

[Files]
Source: "build\Dizzy Studio\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Dizzy Studio"; Filename: "{app}\Dizzy Studio.exe"
Name: "{autodesktop}\Dizzy Studio"; Filename: "{app}\Dizzy Studio.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Dizzy Studio.exe"; Description: "Open Dizzy Studio"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\resources"

[Code]
{ The projects always stay. The model is large, so the person is asked about it. }
procedure CurUninstallStepChanged(Step: TUninstallStep);
var Home: String;
begin
  Home := ExpandConstant('{localappdata}\Dizzy Studio');
  if (Step = usPostUninstall) and DirExists(Home + '\models') then
    if SuppressibleMsgBox('Remove the downloaded model too? It takes 6.6 GB. Your projects stay in ' + Home + '\projects.', mbConfirmation, MB_YESNO, IDNO) = IDYES then
    begin
      DelTree(Home + '\models', True, True, True); DelTree(Home + '\states', True, True, True); DelTree(Home + '\browser-profiles', True, True, True); DelTree(Home + '\window', True, True, True);
    end;
end;
