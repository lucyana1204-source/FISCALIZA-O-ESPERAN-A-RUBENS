# Atualiza o sistema preservando projetos, logotipo, fotos e vozes. Faz backup antes.
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz
$stamp = Get-Date -Format "yyyyMMdd-HHmm"
New-Item -ItemType Directory -Force -Path "backups" | Out-Null
$itens = @("projetos", "assets", "biblioteca") | Where-Object { Test-Path $_ }
Compress-Archive -Path $itens -DestinationPath "backups\backup-$stamp.zip" -Force
Write-Host "Backup salvo em backups\backup-$stamp.zip" -ForegroundColor Green
if (Test-Path ".git") {
    git pull --ff-only
} else {
    Write-Host "Esta pasta não foi instalada com Git. Baixe a versão nova, copie por cima desta pasta e rode este atualizador de novo." -ForegroundColor Yellow
}
& .\.venv\Scripts\python.exe -m pip install --upgrade -r requirements.txt
& .\.venv\Scripts\python.exe -m lfstudio diagnostico
Write-Host "`nAtualização concluída." -ForegroundColor Cyan
