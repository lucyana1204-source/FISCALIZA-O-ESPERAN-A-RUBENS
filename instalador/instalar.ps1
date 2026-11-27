# Instalador do LF STUDIO DIGITAL (Windows 10/11). Só usa ferramentas gratuitas e baixa tudo para esta pasta.
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Passo($t) { Write-Host "`n=== $t" -ForegroundColor Yellow }
function Ok($t) { Write-Host "  OK: $t" -ForegroundColor Green }
function Baixar($url, $dest) {
    Write-Host "  Baixando: $url"
    $curl = Join-Path $env:SystemRoot "System32\curl.exe"
    if (Test-Path $curl) {
        # curl do Windows: mostra a barra de progresso, tenta de novo se cair e retoma downloads parciais
        & $curl -L --fail --retry 6 --retry-delay 4 --retry-all-errors --connect-timeout 30 --speed-time 60 --speed-limit 20000 -C - -o $dest $url
        if ($LASTEXITCODE -ne 0) { throw "Falha ao baixar $url (codigo $LASTEXITCODE)" }
    } else {
        Invoke-WebRequest -Uri $url -OutFile $dest -UseBasicParsing
    }
}

Write-Host "LF STUDIO DIGITAL - instalação" -ForegroundColor Cyan
Write-Host "Nada aqui gera custo: Python, FFmpeg e a voz Kokoro são gratuitos."

# ---------- 1. Python ----------
Passo "1/5  Python"
function AcharPython {
    foreach ($c in @("py -3.12", "py -3.11", "py -3.13", "py -3.10", "python")) {
        try {
            $partes = $c.Split(" ")
            $v = & $partes[0] $partes[1..9] --version 2>$null
            if ($LASTEXITCODE -eq 0 -and $v -match "Python 3\.(1[0-3])") { return $c }
        } catch {}
    }
    return $null
}
$py = AcharPython
if (-not $py) {
    Write-Host "  Python 3.10-3.13 não encontrado. Instalando o Python 3.12 (gratuito) com o winget..."
    winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
    $cand = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
    if (Test-Path $cand) { $py = "`"$cand`"" } else { $py = AcharPython }
}
if (-not $py) { throw "Não consegui instalar o Python. Instale manualmente em https://www.python.org/downloads/ (marque 'Add to PATH') e rode INSTALAR.bat de novo." }
Ok "Python: $py"

# ---------- 2. FFmpeg ----------
Passo "2/5  FFmpeg"
function AcharFFmpeg {
    if (Get-Command ffmpeg -ErrorAction SilentlyContinue) { return (Split-Path (Get-Command ffmpeg).Source) }
    if (Test-Path "ferramentas") {
        $f = Get-ChildItem "ferramentas" -Recurse -Filter "ffmpeg.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($f) { return $f.DirectoryName }
    }
    return $null
}
$ffdir = AcharFFmpeg
if ($ffdir) {
    Ok "FFmpeg ja disponivel em $ffdir"
} else {
    New-Item -ItemType Directory -Force -Path "ferramentas" | Out-Null
    $zip = "ferramentas\ffmpeg.zip"
    $fontes = @("https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip",
                "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip")
    $baixou = $false
    foreach ($u in $fontes) {
        if (Test-Path $zip) { Remove-Item $zip -Force }
        try { Baixar $u $zip; $baixou = $true; break } catch { Write-Host "  Fonte falhou, tentando outra..." -ForegroundColor Yellow }
    }
    if (-not $baixou) { throw "Nao consegui baixar o FFmpeg. Verifique a internet e rode INSTALAR.bat de novo." }
    if (Test-Path "ferramentas\tmp") { Remove-Item "ferramentas\tmp" -Recurse -Force }
    Expand-Archive -Path $zip -DestinationPath "ferramentas\tmp" -Force
    $exe = Get-ChildItem "ferramentas\tmp" -Recurse -Filter "ffmpeg.exe" | Select-Object -First 1
    if (-not $exe) { throw "ffmpeg.exe nao encontrado dentro do arquivo baixado." }
    New-Item -ItemType Directory -Force -Path "ferramentas\ffmpeg\bin" | Out-Null
    Copy-Item $exe.FullName "ferramentas\ffmpeg\bin\ffmpeg.exe" -Force
    $probe = Join-Path $exe.DirectoryName "ffprobe.exe"
    if (Test-Path $probe) { Copy-Item $probe "ferramentas\ffmpeg\bin\ffprobe.exe" -Force }
    Remove-Item "ferramentas\tmp", $zip -Recurse -Force
    $ffdir = Join-Path $raiz "ferramentas\ffmpeg\bin"
    Ok "FFmpeg instalado em $ffdir"
}
$env:PATH = "$ffdir;$env:PATH"

# ---------- 3. Ambiente Python ----------
Passo "3/5  Bibliotecas (ambiente isolado .venv)"
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    $partes = $py.Split(" ")
    & $partes[0] $partes[1..9] -m venv .venv
}
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
Ok "Bibliotecas instaladas"

# ---------- 4. Voz feminina pt-BR (Kokoro, Apache-2.0, offline) ----------
Passo "4/5  Voz feminina em português do Brasil (cerca de 350 MB, só na primeira vez)"
New-Item -ItemType Directory -Force -Path "voz" | Out-Null
$base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
if (-not (Test-Path "voz\kokoro-v1.0.onnx") -or (Get-Item "voz\kokoro-v1.0.onnx").Length -lt 300MB) {
    Baixar "$base/kokoro-v1.0.onnx" "voz\kokoro-v1.0.onnx"
}
if (-not (Test-Path "voz\voices-v1.0.bin")) { Baixar "$base/voices-v1.0.bin" "voz\voices-v1.0.bin" }
Ok "Voz instalada"

# ---------- 5. Pastas, teste e atalho ----------
Passo "5/5  Verificação e atalho"
foreach ($d in "projetos", "assets\logo", "assets\fotos", "assets\musica") { New-Item -ItemType Directory -Force -Path $d | Out-Null }
& .\.venv\Scripts\python.exe -m lfstudio diagnostico
try { & "$PSScriptRoot\criar_icone.ps1"; Ok "Ícone criado na Área de Trabalho e no Menu Iniciar" } catch { Write-Host "  (ícone não criado: rode CRIAR_ICONE.bat)" }

Write-Host "`nINSTALAÇÃO CONCLUÍDA. Dê duplo clique em 'LF STUDIO DIGITAL' na Área de Trabalho (ou INICIAR.bat)." -ForegroundColor Cyan
