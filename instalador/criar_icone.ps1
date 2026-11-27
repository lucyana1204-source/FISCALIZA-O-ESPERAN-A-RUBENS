# Cria os ícones "LF STUDIO DIGITAL" na Área de Trabalho e no Menu Iniciar.
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot
$ico = Join-Path $raiz "lfstudio\web\lf_studio.ico"
$sh = New-Object -ComObject WScript.Shell
$destinos = @(
    (Join-Path ([Environment]::GetFolderPath('Desktop')) "LF STUDIO DIGITAL.lnk"),
    (Join-Path ([Environment]::GetFolderPath('Programs')) "LF STUDIO DIGITAL.lnk")
)
foreach ($d in $destinos) {
    $l = $sh.CreateShortcut($d)
    $l.TargetPath = Join-Path $raiz "INICIAR.bat"
    $l.WorkingDirectory = $raiz
    $l.IconLocation = $ico
    $l.WindowStyle = 7
    $l.Description = "LF STUDIO DIGITAL - Fábrica de Reels Contábeis e Tributários"
    $l.Save()
    Write-Host "Ícone criado: $d" -ForegroundColor Green
}
