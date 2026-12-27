# Windows: puts in an old build (0.0.1), lets it find the new one and checks that it changed by itself. Once installed, once portable.
# -Real: the update comes from the published GitHub release. Without it: from the files of this build
param([switch]$Real, [string]$Want)
$ErrorActionPreference = "Stop"; $env:LO_AUTO = "1"
if (-not $Real) {
  $env:LO_FEED = "http://127.0.0.1:9123"
  $z = Get-Item new\LightsOut-Windows-Portable.zip
  @{ versionName = $Want; windows = @{ zip = "http://127.0.0.1:9123/LightsOut-Windows-Portable.zip"; size = $z.Length; sha256 = (Get-FileHash $z).Hash.ToLower() } } | ConvertTo-Json | Set-Content -Encoding ascii new\feed.json
  Start-Process python -ArgumentList "-m", "http.server", "9123", "-d", "new" -WindowStyle Hidden
}
$name = "Lights Out - Patient Zero"; $log = "$env:APPDATA\lights-out-patient-zero\update.log"
function Try-It($exe, $kind) {
  if (-not (Test-Path $exe)) { throw "$kind : $exe is missing" }
  $was = (Get-Item $exe).VersionInfo.ProductVersion; Write-Host "$kind : starting $was"; Start-Process $exe
  for ($i = 0; $i -lt 90; $i++) {
    Start-Sleep 5; $v = if (Test-Path $exe) { (Get-Item $exe).VersionInfo.ProductVersion } else { "-" }
    if ($v -like "$Want*") {
      Start-Sleep 25; $p = Get-Process -Name $name -ErrorAction SilentlyContinue
      Get-ChildItem "$env:APPDATA" -Filter "lights*" ; Get-ChildItem "$env:APPDATA" -Recurse -Filter update*.log -ErrorAction SilentlyContinue | Get-Content
      if (-not $p) { throw "$kind : it changed to $v but did not open again" }
      Write-Host "$kind : now $v, and it opened again"; $p | Stop-Process -Force; Start-Sleep 5; return
    }
  }
  Get-ChildItem "$env:APPDATA" -Recurse -Filter update*.log -ErrorAction SilentlyContinue | Get-Content; throw "$kind : still $v"
}
Expand-Archive old\LightsOut-Windows-Portable.zip portable -Force; Try-It "$pwd\portable\$name.exe" "portable"
Start-Process old\LightsOut-Windows-Setup.exe -ArgumentList "/S" -Wait; Start-Sleep 5
$inst = Get-ChildItem "$env:LOCALAPPDATA\Programs", "$env:ProgramFiles" -Recurse -Filter "$name.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
Get-Process -Name $name -ErrorAction SilentlyContinue | Stop-Process -Force
Try-It $inst.FullName "installed"
