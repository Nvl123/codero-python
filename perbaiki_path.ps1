# perbaiki_path.ps1
# Mencari folder Scripts Python (tempat pip.exe & codero.exe terpasang) dan
# menambahkannya ke PATH user Windows. Mendukung beberapa versi Python.
# Jalankan sekali, lalu tutup SEMUA jendela PowerShell/CMD/VS Code dan buka lagi.

$ErrorActionPreference = "Stop"

$script:scriptsDirs = @()

function Add-ScriptsDir {
    param([string]$Dir)
    if (-not $Dir) { return }
    $trimmed = $Dir.Trim().Trim('"').TrimEnd("\")
    if (-not $trimmed) { return }
    if ($script:scriptsDirs -notcontains $trimmed) {
        $script:scriptsDirs += $trimmed
    }
}

function Get-ScriptsFolderFromExe {
    param(
        [string]$Exe,
        [string[]]$PrefixArgs = @()
    )
    try {
        $argList = @()
        $argList += $PrefixArgs
        $argList += @("-c", "import sysconfig; print(sysconfig.get_path('scripts'))")
        $output = & $Exe @argList 2>$null
        if ($LASTEXITCODE -eq 0 -and $output) {
            $pathText = (($output | Select-Object -First 1) -as [string]).Trim()
            if ($pathText) { return $pathText }
        }
    } catch {
        # Coba kandidat Python berikutnya.
    }
    return $null
}

function Get-InstalledPythonExes {
    $paths = @()

    try {
        $pyCmd = Get-Command "py.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($pyCmd -and $pyCmd.Source) {
            $listed = & $pyCmd.Source -0p 2>$null
            foreach ($line in @($listed)) {
                if ("$line" -match '([A-Za-z]:\\.*?\.exe)\s*$') {
                    $candidate = $Matches[1].Trim()
                    if ((Test-Path $candidate) -and ($paths -notcontains $candidate)) {
                        $paths += $candidate
                    }
                }
            }
        }
    } catch {
        # py launcher tidak tersedia / gagal membaca daftar Python.
    }

    try {
        $pythonCmds = @(Get-Command "python" -All -ErrorAction SilentlyContinue)
        foreach ($cmd in $pythonCmds) {
            $source = "$($cmd.Source)"
            if (-not $source) { continue }
            if ($source -match '\\Microsoft\\WindowsApps\\') { continue }
            if (-not $source.ToLower().EndsWith(".exe")) { continue }
            if ((Test-Path $source) -and ($paths -notcontains $source)) {
                $paths += $source
            }
        }
    } catch {
        # Lewati kandidat dari Get-Command.
    }

    return $paths
}

# 1. Folder Scripts dari Python utama (python lalu py -3).
$primaryScripts = $null
$primaryCommand = "python"
$attempts = @(
    @{ Exe = "python"; Prefix = @() },
    @{ Exe = "py"; Prefix = @("-3") }
)

foreach ($attempt in $attempts) {
    $scripts = Get-ScriptsFolderFromExe -Exe $attempt.Exe -PrefixArgs $attempt.Prefix
    if ($scripts -and (Test-Path $scripts)) {
        $primaryScripts = $scripts
        if ($attempt.Exe -eq "py") { $primaryCommand = "py" }
        break
    }
}

if ($primaryScripts) {
    Add-ScriptsDir $primaryScripts
}

# 2. Cek semua Python yang terdaftar (termasuk Microsoft Store / Python lain).
foreach ($pythonExe in @(Get-InstalledPythonExes)) {
    $scripts = Get-ScriptsFolderFromExe -Exe $pythonExe
    if ($scripts -and (Test-Path $scripts)) {
        Add-ScriptsDir $scripts
    }
}

# 3. Cari folder Scripts user/Store yang umum dipakai pip --user & Microsoft Store.
$wildcardScripts = @(
    (Join-Path $env:APPDATA "Python\Python*\Scripts"),
    (Join-Path $env:LOCALAPPDATA "Python\*\Scripts"),
    (Join-Path $env:LOCALAPPDATA "Programs\Python\Python*\Scripts"),
    (Join-Path $env:LOCALAPPDATA "Packages\PythonSoftwareFoundation.Python.*\LocalCache\local-packages\Python*\Scripts")
)

foreach ($pattern in $wildcardScripts) {
    try {
        $foundDirs = @(Get-ChildItem -Path $pattern -Directory -ErrorAction SilentlyContinue)
        foreach ($dir in $foundDirs) {
            Add-ScriptsDir $dir.FullName
        }
    } catch {
        # Pola tidak ada di laptop ini.
    }
}

# 4. Temukan folder yang benar-benar berisi codero.exe.
$coderoDirs = @()
foreach ($dir in $script:scriptsDirs) {
    $coderoExe = Join-Path $dir "codero.exe"
    if (Test-Path $coderoExe) {
        $coderoDirs += $dir
    }
}

$dirsToAdd = @()
foreach ($dir in $coderoDirs) {
    if ($dirsToAdd -notcontains $dir) { $dirsToAdd += $dir }
}
if ($primaryScripts -and (Test-Path $primaryScripts) -and ($dirsToAdd -notcontains $primaryScripts)) {
    $primaryHasPipOrCodero = (Test-Path (Join-Path $primaryScripts "pip.exe")) -or (Test-Path (Join-Path $primaryScripts "codero.exe"))
    if ($primaryHasPipOrCodero) {
        $dirsToAdd += $primaryScripts
    }
}

if ($coderoDirs.Count -gt 0) {
    foreach ($dir in $coderoDirs) {
        Write-Host "[OK] codero.exe ditemukan:" -ForegroundColor Green
        Write-Host "     $(Join-Path $dir 'codero.exe')"
    }
} else {
    Write-Host "[!] codero.exe belum ditemukan di folder Scripts Python yang terdeteksi." -ForegroundColor Yellow
}

# 5. Tambahkan folder yang relevan ke PATH user (tanpa duplikat).
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($null -eq $userPath) { $userPath = "" }

$entries = @(
    $userPath -split ";" |
        ForEach-Object { $_.Trim() } |
        Where-Object { $_ -ne "" }
)

$userPathChanged = $false
$newlyAdded = @()
foreach ($dir in $dirsToAdd) {
    $normalized = $dir.TrimEnd("\")
    $alreadyInUserPath = $entries | Where-Object { $_.TrimEnd("\") -ieq $normalized }
    if (-not $alreadyInUserPath) {
        $entries += $dir
        $newlyAdded += $dir
        $userPathChanged = $true
    }
}

if ($userPathChanged) {
    $newPath = ($entries -join ";")
    [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
    Write-Host "[OK] Folder berikut ditambahkan ke PATH user:" -ForegroundColor Green
    foreach ($dir in $newlyAdded) {
        Write-Host "     $dir"
    }
} else {
    Write-Host "[OK] Folder Scripts yang dibutuhkan sudah ada di PATH user." -ForegroundColor Green
}

# 6. Terapkan juga ke terminal yang sedang dipakai sekarang.
$processEntries = @(
    $env:Path -split ";" |
        ForEach-Object { $_.Trim() } |
        Where-Object { $_ -ne "" }
)
foreach ($dir in $dirsToAdd) {
    $normalized = $dir.TrimEnd("\")
    $alreadyInProcessPath = $processEntries | Where-Object { $_.TrimEnd("\") -ieq $normalized }
    if (-not $alreadyInProcessPath) {
        $processEntries += $dir
    }
}
$env:Path = ($processEntries -join ";")

$pipReady = (Get-Command pip -ErrorAction SilentlyContinue) -or (Get-Command pip3 -ErrorAction SilentlyContinue)
if ($pipReady) {
    Write-Host ""
    Write-Host "[OK] Perintah 'pip' siap dipakai di terminal ini." -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "[!] 'pip' belum dikenali di terminal ini. Coba jalankan: $primaryCommand -m ensurepip --upgrade" -ForegroundColor Yellow
}

$coderoReady = Get-Command codero -ErrorAction SilentlyContinue
if ($coderoReady) {
    Write-Host "[OK] Perintah 'codero' siap dipakai di terminal ini." -ForegroundColor Green
    Write-Host "     Coba: codero list"
    Write-Host ""
    Write-Host "[i] Kalau jendela PowerShell/CMD/VS Code yang LAMA masih bilang 'not recognized'," -ForegroundColor Cyan
    Write-Host "    tutup SEMUA jendela terminal/VS Code lalu buka lagi (jangan hanya tab baru)."
} else {
    Write-Host ""
    Write-Host "[X] Perintah 'codero' belum siap dipakai." -ForegroundColor Red
    if ($coderoDirs.Count -eq 0) {
        Write-Host "    Package codero-cli belum terpasang di Python yang terdeteksi." -ForegroundColor Yellow
        Write-Host "    Install dulu dengan Python yang sama, lalu jalankan skrip ini lagi:"
        Write-Host "    $primaryCommand -m pip install --force-reinstall https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip"
    } else {
        Write-Host "    File codero.exe ada, tetapi belum terbaca di sesi ini." -ForegroundColor Yellow
        Write-Host "    Tutup SEMUA jendela PowerShell/CMD/VS Code lalu buka lagi."
        Write-Host "    Sementara itu kamu selalu bisa memakai: $primaryCommand -m codero_cli --version"
    }
}
