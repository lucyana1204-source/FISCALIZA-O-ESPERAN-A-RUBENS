# Cria os icones LF STUDIO DIGITAL na Area de Trabalho e no Menu Iniciar (arquivo somente ASCII).
$ErrorActionPreference = "Continue"
$raiz = Split-Path -Parent $PSScriptRoot
$ico = Join-Path $raiz "lfstudio\web\lf_studio.ico"
$alvo = Join-Path $raiz "INICIAR.bat"
Write-Host "Pasta do programa: $raiz"
if (-not (Test-Path $alvo)) { Write-Host "ERRO: INICIAR.bat nao encontrado em $raiz" -ForegroundColor Red; exit 1 }
if (-not (Test-Path $ico)) { Write-Host "AVISO: icone lf_studio.ico nao encontrado; o atalho usara o icone padrao." -ForegroundColor Yellow }
$sh = New-Object -ComObject WScript.Shell
$pastas = @{}
$pastas["Area de Trabalho"] = [Environment]::GetFolderPath('Desktop')
$pastas["Area de Trabalho (publica)"] = [Environment]::GetFolderPath('CommonDesktopDirectory')
$pastas["Menu Iniciar"] = [Environment]::GetFolderPath('Programs')
$criados = 0
foreach ($nome in $pastas.Keys) {
    $pasta = $pastas[$nome]
    if (-not $pasta -or -not (Test-Path $pasta)) { continue }
    try {
        $arq = Join-Path $pasta "LF STUDIO DIGITAL.lnk"
        $l = $sh.CreateShortcut($arq)
        $l.TargetPath = $alvo
        $l.WorkingDirectory = $raiz
        if (Test-Path $ico) { $l.IconLocation = "$ico,0" }
        $l.WindowStyle = 7
        $l.Description = "LF STUDIO DIGITAL"
        $l.Save()
        if (Test-Path $arq) { Write-Host "OK  $nome -> $arq" -ForegroundColor Green; $criados++ }
    } catch { Write-Host "Nao foi possivel criar em $nome ($pasta): $($_.Exception.Message)" -ForegroundColor Yellow }
}
if ($criados -eq 0) { Write-Host "Nenhum icone foi criado. Use o metodo manual descrito em docs/INSTALACAO.md" -ForegroundColor Red; exit 1 }
