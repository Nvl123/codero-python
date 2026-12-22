# perbaiki_path.ps1
# Menambahkan folder Scripts Python (tempat pip.exe & codero.exe terpasang) ke PATH user Windows.
# Jalankan sekali, lalu buka ulang CMD / PowerShell / VS Code.

$ErrorActionPreference = "Stop"

function Get-PythonScriptsFolder {
    $attempts = @(
        @{ Exe = "python"; Args = @("-c", "import sysconfig; print(sysconfig.get_path('scripts'))") },
        @{ Exe = "py"; Args = @("-3", "-c", "import sysconfig; print(sysconfig.get_path('scripts'))") }
    )

    foreach ($attempt in $attempts) {
        try {
            $output = & $attempt.Exe @($attempt.Args) 2>$null
            if ($LASTEXITCODE -eq 0 -and $output) {
                $path = ("$($output | Select-Object -First 1)").Trim()
                if ($path) { return $path }
            }
        } catch {
            # Coba kandidat Python berikutnya.
        }
    }
    return $null
}

$scripts = Get-PythonScriptsFolder
if (-not $scripts) {
    Write-Host "[X] Python tidak ditemukan. Pastikan perintah 'python' atau 'py' bisa dijalankan." -ForegroundColor Red
    exit 1
}

$pipExe = Join-Path $scripts "pip.exe"
if (-not (Test-Path $pipExe)) {
    Write-Host "[!] Folder Scripts ditemukan: $scripts"
    Write-Host "    Tapi pip.exe belum ada di sana. Coba jalankan:"
    Write-Host "    python -m ensurepip --upgrade"
}

$coderoExe = Join-Path $scripts "codero.exe"
if (-not (Test-Path $coderoExe)) {
    Write-Host "[!] Folder Scripts ditemukan: $scripts"
    Write-Host "    Tapi codero.exe belum ada di sana. Install dulu dengan:"
    Write-Host "    python -m pip install https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip"
}

$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($null -eq $userPath) { $userPath = "" }

$entries = $userPath -split ";" | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" }
$alreadyInUserPath = $entries | Where-Object { $_.TrimEnd("\") -ieq $scripts.TrimEnd("\") }

if (-not $alreadyInUserPath) {
    $newPath = if ($userPath.Trim() -eq "") { $scripts } else { $userPath.TrimEnd(";") + ";" + $scripts }
    [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
    Write-Host "[OK] Folder Scripts ditambahkan ke PATH user:" -ForegroundColor Green
    Write-Host "     $scripts"
} else {
    Write-Host "[OK] Folder Scripts sudah ada di PATH user:" -ForegroundColor Green
    Write-Host "     $scripts"
}

# Terapkan juga ke terminal yang sedang dipakai sekarang.
$processEntries = $env:Path -split ";" | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" }
$alreadyInProcessPath = $processEntries | Where-Object { $_.TrimEnd("\") -ieq $scripts.TrimEnd("\") }
if (-not $alreadyInProcessPath) {
    $env:Path = $env:Path.TrimEnd(";") + ";" + $scripts
}

$pipReady = (Get-Command pip -ErrorAction SilentlyContinue) -or (Get-Command pip3 -ErrorAction SilentlyContinue)
if ($pipReady) {
    Write-Host ""
    Write-Host "[OK] Perintah 'pip' siap dipakai di terminal ini." -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "[!] 'pip' belum dikenali di terminal ini. Coba jalankan: python -m ensurepip --upgrade" -ForegroundColor Yellow
}

if (Get-Command codero -ErrorAction SilentlyContinue) {
    Write-Host "[OK] Perintah 'codero' siap dipakai di terminal ini." -ForegroundColor Green
    Write-Host "     Coba: codero list"
} else {
    Write-Host ""
    Write-Host "[!] Tutup lalu buka ulang CMD / PowerShell / VS Code, lalu coba: codero list" -ForegroundColor Yellow
}
