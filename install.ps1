# ==============================================================================
#  MyDev Deploy Universal Installer (Windows PowerShell)
#  Organization: MyDev Studio (https://github.com/mydev-studio)
#  Repository:   https://github.com/mydev-studio/mydev-deploy
# ==============================================================================

[CmdletBinding()]
param (
    [ValidateSet("global", "project", "")]
    [string]$Scope = "",
    [switch]$NonInteractive
)

$ErrorActionPreference = "Stop"
$RepoUrl = "https://github.com/mydev-studio/mydev-deploy.git"
$PluginName = "mydev-deploy"

try { Clear-Host } catch {}
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "           MyDev Deploy — Universal Installer               " -ForegroundColor Cyan
Write-Host "                  Part of MyDev Studio                      " -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Stage 5: Zero-Ops CI/CD, Safe Launch, Smoke Tests & Rollback.`n" -ForegroundColor Gray

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Git tidak ditemukan di komputer ini." -ForegroundColor Red
    Write-Host "Silakan install Git terlebih dahulu: winget install Git.Git`n" -ForegroundColor Yellow
    exit 1
}

$choice = $Scope
if (-not $choice) {
    if ($NonInteractive) {
        $choice = "global"
    } else {
        Write-Host "Pilih mode instalasi yang Anda inginkan:`n" -ForegroundColor Yellow
        Write-Host "  [1] Global Installation (Rekomendasi - install 1x untuk SEMUA project)" -ForegroundColor White
        Write-Host "      -> Lokasi: $HOME\.gemini\config\plugins\$PluginName" -ForegroundColor Gray
        Write-Host "      -> Otomatis aktif di semua workspace/project di komputer ini.`n" -ForegroundColor Gray

        $currentDir = (Get-Location).Path
        Write-Host "  [2] Project-Scoped Installation (Khusus 1 project / repo tim)" -ForegroundColor White
        Write-Host "      -> Lokasi: $currentDir\.agents\plugins\$PluginName" -ForegroundColor Gray
        Write-Host "      -> Hanya aktif di folder project saat ini: $currentDir`n" -ForegroundColor Gray

        $inputChoice = Read-Host "Masukkan pilihan [1 atau 2] (Default: 1)"
        if ($inputChoice -eq "2") { $choice = "project" } else { $choice = "global" }
    }
}

if ($choice -eq "project") {
    $targetDir = Join-Path (Get-Location) ".agents\plugins\$PluginName"
    Write-Host "`nMemilih instalasi: Project-Scoped" -ForegroundColor Cyan
} else {
    $targetDir = Join-Path $HOME ".gemini\config\plugins\$PluginName"
    Write-Host "`nMemilih instalasi: Global" -ForegroundColor Cyan
}

Write-Host "Target direktori: $targetDir" -ForegroundColor Gray

$parentDir = Split-Path -Parent $targetDir
if (-not (Test-Path $parentDir)) {
    New-Item -ItemType Directory -Path $parentDir -Force | Out-Null
}

if (Test-Path "$targetDir\.git") {
    Write-Host "`nPlugin sudah terpasang. Mengambil pembaruan terbaru (git pull)..." -ForegroundColor Yellow
    $prevErrorAction = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        & git -C $targetDir pull --rebase 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "Berhasil diperbarui ke versi terbaru!" -ForegroundColor Green
        } else {
            Write-Host "Peringatan: git pull gagal (mungkin offline atau ada perubahan lokal). Menggunakan versi lokal saat ini." -ForegroundColor DarkYellow
        }
    } finally {
        $ErrorActionPreference = $prevErrorAction
    }
} elseif (-not (Test-Path $targetDir)) {
    Write-Host "`nMengunduh $PluginName dari GitHub..." -ForegroundColor Yellow
    $prevErrorAction = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        & git clone $RepoUrl $targetDir
        if ($LASTEXITCODE -ne 0) {
            throw "git clone gagal dengan exit code $LASTEXITCODE"
        }
    } finally {
        $ErrorActionPreference = $prevErrorAction
    }
    Write-Host "Berhasil di-clone ke: $targetDir" -ForegroundColor Green
} else {
    Write-Host "`nDirektori $targetDir sudah ada (bukan git repo). Melewati clone." -ForegroundColor Yellow
}

Write-Host "`n============================================================" -ForegroundColor Green
Write-Host "  MyDev Deploy Berhasil Terpasang!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host "Mode   : $choice" -ForegroundColor White
Write-Host "Lokasi : $targetDir" -ForegroundColor Gray
Write-Host "`nLangkah selanjutnya:" -ForegroundColor White
Write-Host "  1. Reload / Restart Antigravity jika plugin belum langsung muncul." -ForegroundColor Gray
Write-Host "  2. Cek Customizations -> Plugins (MyDev Deploy). Opsional: aktifkan Vercel/Cloudflare/Supabase/Sentry MCP di mcp_config.optional.json." -ForegroundColor Gray
Write-Host "Repository: https://github.com/mydev-studio/mydev-deploy`n" -ForegroundColor Gray
