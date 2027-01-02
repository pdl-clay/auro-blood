param([Parameter(Mandatory = $true)][string]$Auro, [string]$WorkRoot = $env:TEMP)
$ErrorActionPreference = 'Stop'
$Auro = (Resolve-Path -LiteralPath $Auro).Path
$work = Join-Path $WorkRoot ('auro-windows-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $work | Out-Null
$watcher = $null
$originalPath = $env:PATH
Push-Location $work
try {
    & $Auro new demo
    if ($LASTEXITCODE -ne 0) { throw 'Windows scaffold failed' }
    $first = & $Auro dev demo
    if ($LASTEXITCODE -ne 0 -or ($first -join "`n") -notmatch 'count=1 label=v1') { throw 'Initial Windows dev failed' }

    $view = Join-Path $work 'demo/view/lib.blood'
    $stdout = Join-Path $work 'watch.out'
    $stderr = Join-Path $work 'watch.err'
    $watcher = Start-Process -FilePath $Auro -ArgumentList 'dev demo --watch' -WorkingDirectory $work -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
    function Wait-ForOutput($file, $pattern) {
        $deadline = [datetime]::UtcNow.AddSeconds(65)
        do {
            if (Test-Path -LiteralPath $file) {
                if (Select-String -LiteralPath $file -Pattern $pattern -Quiet) { return }
            }
            $watcher.Refresh()
            if ($watcher.HasExited) { break }
            Start-Sleep -Milliseconds 150
        } while ([datetime]::UtcNow -lt $deadline)
        throw "Watch output missing: $pattern"
    }
    Wait-ForOutput $stdout 'count=1 label=v1'
    $valid = Get-Content -LiteralPath $view -Raw
    $invalid = [string][char]27 + '[31m this cannot compile'
    Set-Content -LiteralPath $view -Encoding Ascii $invalid
    Wait-ForOutput $stderr 'Windows app build failed'
    if (Select-String -LiteralPath $stderr -SimpleMatch ([string][char]27) -Quiet) { throw 'Windows build error leaked a raw ESC byte' }
    if (-not (Select-String -LiteralPath $stderr -SimpleMatch '\u001b' -Quiet)) { throw 'Windows build error did not escape ESC' }
    Set-Content -LiteralPath $view -Encoding Ascii $valid.Replace('"v1"', '"v2"')
    Wait-ForOutput $stdout 'count=1 label=v2'
    Wait-ForOutput $stderr 'restarted \(Windows rebuild; in-memory state reset\)'
    Stop-Process -Id $watcher.Id -ErrorAction Stop
    $watcher.WaitForExit()
    $watcher = $null
    Write-Host 'PASS: REG-034 Windows dev rebuilds after edits and recovers from a failed edit'

    Set-Content -LiteralPath $view -Encoding Ascii $invalid
    $badOut = Join-Path $work 'bad-bundle.out'
    $badErr = Join-Path $work 'bad-bundle.err'
    $bad = Start-Process -FilePath $Auro -ArgumentList 'bundle', 'demo', '--name', 'demo', '--out', 'dist-bad' -WorkingDirectory $work -Wait -PassThru -RedirectStandardOutput $badOut -RedirectStandardError $badErr
    if ($bad.ExitCode -eq 0) { throw 'Expected the invalid source bundle to fail' }
    if (Select-String -LiteralPath $badErr -SimpleMatch ([string][char]27) -Quiet) { throw 'Windows bundle error leaked a raw ESC byte' }
    if (-not (Select-String -LiteralPath $badErr -SimpleMatch '\u001b' -Quiet)) { throw 'Windows bundle error did not escape ESC' }
    Set-Content -LiteralPath $view -Encoding Ascii $valid.Replace('"v1"', '"v2"')

    & $Auro bundle demo --name demo --app-version 2.4.1 --out dist
    if ($LASTEXITCODE -ne 0) { throw 'Windows bundle failed' }
    $archive = Join-Path $work 'dist/demo-2.4.1-windows-x86_64.zip'
    $checksum = Get-Content -LiteralPath "$archive.blake3" -Raw
    if ($checksum -notmatch '^[a-f0-9]{64}  demo-2\.4\.1-windows-x86_64\.zip\s*$') { throw 'Wrong ZIP sidecar' }
    $extract = Join-Path $work 'relocated bundle'
    Expand-Archive -LiteralPath $archive -DestinationPath $extract
    $manifest = Get-Content -LiteralPath (Join-Path $extract 'bundle-manifest.json') -Raw | ConvertFrom-Json
    if ($manifest.version -ne '2.4.1' -or $manifest.target -ne 'windows-x86_64' -or $manifest.binary_rel -ne 'demo.exe' -or $manifest.includes_wgpu) { throw 'Wrong ZIP bundle manifest' }
    $env:PATH = "$env:SystemRoot\System32;$env:SystemRoot"
    if (Get-Command blood -ErrorAction SilentlyContinue) { throw 'Blood is on the clean runtime PATH' }
    $output = & (Join-Path $extract $manifest.binary_rel)
    if ($LASTEXITCODE -ne 0 -or ($output -join "`n") -notmatch 'count=1 label=v2') { throw 'Extracted Windows executable failed' }
    Write-Host 'PASS: REG-035 portable Windows ZIP runs with no Blood on PATH'

    $env:PATH = $originalPath
    & $Auro bundle demo --entry host.main --name demo --app-version 2.4.1 --out dist-installer --installer
    if ($LASTEXITCODE -ne 0) { throw 'Windows installer bundle failed' }
    $installer = Join-Path $work 'dist-installer/demo-2.4.1-windows-x86_64-setup.exe'
    if (-not (Test-Path -LiteralPath $installer)) { throw 'Installer executable missing' }
    $installerChecksum = Get-Content -LiteralPath "$installer.blake3" -Raw
    if ($installerChecksum -notmatch '^[a-f0-9]{64}  demo-2\.4\.1-windows-x86_64-setup\.exe\s*$') { throw 'Wrong installer sidecar' }
    & $installer --verify-only
    if ($LASTEXITCODE -ne 0) { throw 'Installer --verify-only failed' }
    $installDir = Join-Path $work 'installed demo'
    & $installer --silent --dir $installDir
    if ($LASTEXITCODE -ne 0) { throw 'Installer --silent install failed' }
    if (-not (Test-Path -LiteralPath (Join-Path $installDir 'demo.exe'))) { throw 'Installed demo.exe missing' }
    $env:PATH = "$env:SystemRoot\System32;$env:SystemRoot"
    if (Get-Command blood -ErrorAction SilentlyContinue) { throw 'Blood is on the clean runtime PATH' }
    $installedOutput = & (Join-Path $installDir 'demo.exe')
    if ($LASTEXITCODE -ne 0 -or ($installedOutput -join "`n") -notmatch 'count=1 label=v2') { throw 'Installed Windows executable failed' }
    & $installer --uninstall --silent --dir $installDir
    if ($LASTEXITCODE -ne 0) { throw 'Installer --uninstall failed' }
    if (Test-Path -LiteralPath (Join-Path $installDir 'demo.exe')) { throw 'Installed demo.exe was not removed' }
    if (Test-Path -LiteralPath (Join-Path $installDir 'bundle-manifest.json')) { throw 'Installed bundle manifest was not removed' }
    Write-Host 'PASS: REG-089 Windows --installer verifies, installs, runs standalone, and uninstalls'

    $env:PATH = $originalPath
    & $Auro bundle demo --entry host.main --name demo --app-version 2.4.1 --out dist-nsis --nsis
    if ($LASTEXITCODE -ne 0) { throw 'Windows NSIS bundle failed' }
    $nsisInstaller = Join-Path $work 'dist-nsis/demo-2.4.1-windows-x86_64-nsis-setup.exe'
    if (-not (Test-Path -LiteralPath $nsisInstaller)) { throw 'NSIS installer missing' }
    $nsisChecksum = Get-Content -LiteralPath "$nsisInstaller.blake3" -Raw
    if ($nsisChecksum -notmatch '^[a-f0-9]{64}  demo-2\.4\.1-windows-x86_64-nsis-setup\.exe\s*$') { throw 'Wrong NSIS sidecar' }
    $nsisDir = Join-Path $work 'nsis-install'
    $nsisProc = Start-Process -FilePath $nsisInstaller -ArgumentList "/S /D=$nsisDir" -PassThru -Wait
    if ($nsisProc.ExitCode -ne 0) { throw "NSIS silent install failed: $($nsisProc.ExitCode)" }
    if (-not (Test-Path -LiteralPath (Join-Path $nsisDir 'demo.exe'))) { throw 'NSIS installed demo.exe missing' }
    $env:PATH = "$env:SystemRoot\System32;$env:SystemRoot"
    if (Get-Command blood -ErrorAction SilentlyContinue) { throw 'Blood is on the clean runtime PATH' }
    $nsisOutput = & (Join-Path $nsisDir 'demo.exe')
    if ($LASTEXITCODE -ne 0 -or ($nsisOutput -join "`n") -notmatch 'count=1 label=v2') { throw 'NSIS installed Windows executable failed' }
    $nsisUninstaller = Join-Path $nsisDir 'Uninstall.exe'
    $nsisUninstallProc = Start-Process -FilePath $nsisUninstaller -ArgumentList '/S' -PassThru -Wait
    if ($nsisUninstallProc.ExitCode -ne 0) { throw "NSIS silent uninstall failed: $($nsisUninstallProc.ExitCode)" }
    if (Test-Path -LiteralPath (Join-Path $nsisDir 'demo.exe')) { throw 'NSIS uninstall did not remove demo.exe' }
    $env:PATH = $originalPath
    Write-Host 'PASS: REG-098 Windows --nsis builds, installs silently, runs standalone, and uninstalls'

    & $Auro bundle demo --entry host.main --name demo --app-version 2.4.1 --out dist-msi --msi
    if ($LASTEXITCODE -ne 0) { throw 'Windows MSI bundle failed' }
    $msi = Join-Path $work 'dist-msi/demo-2.4.1-windows-x86_64.msi'
    if (-not (Test-Path -LiteralPath $msi)) { throw 'MSI installer missing' }
    $msiChecksum = Get-Content -LiteralPath "$msi.blake3" -Raw
    if ($msiChecksum -notmatch '^[a-f0-9]{64}  demo-2\.4\.1-windows-x86_64\.msi\s*$') { throw 'Wrong MSI sidecar' }
    $msiInstallProc = Start-Process -FilePath 'msiexec.exe' -ArgumentList "/i `"$msi`" /qn /norestart" -PassThru -Wait
    if ($msiInstallProc.ExitCode -ne 0) { throw "MSI silent install failed: $($msiInstallProc.ExitCode)" }
    $msiExe = Join-Path $env:LOCALAPPDATA 'demo\demo.exe'
    if (-not (Test-Path -LiteralPath $msiExe)) { throw 'MSI installed demo.exe missing' }
    $env:PATH = "$env:SystemRoot\System32;$env:SystemRoot"
    if (Get-Command blood -ErrorAction SilentlyContinue) { throw 'Blood is on the clean runtime PATH' }
    $msiOutput = & $msiExe
    if ($LASTEXITCODE -ne 0 -or ($msiOutput -join "`n") -notmatch 'count=1 label=v2') { throw 'MSI installed Windows executable failed' }
    $env:PATH = $originalPath
    $msiUninstallProc = Start-Process -FilePath 'msiexec.exe' -ArgumentList "/x `"$msi`" /qn /norestart" -PassThru -Wait
    if ($msiUninstallProc.ExitCode -ne 0) { throw "MSI silent uninstall failed: $($msiUninstallProc.ExitCode)" }
    if (Test-Path -LiteralPath $msiExe) { throw 'MSI uninstall did not remove demo.exe' }
    Write-Host 'PASS: REG-099 Windows --msi builds, installs per-user, runs standalone, and uninstalls'

    $env:PATH = $originalPath
    $updateFixtures = Join-Path $PSScriptRoot 'fixtures/update'
    $pubkey = (Get-Content -LiteralPath (Join-Path $updateFixtures 'pubkey.hex') -Raw).Trim()
    $manifest1 = Join-Path $updateFixtures 'manifest-1.0.0.json'
    $sig1 = Join-Path $updateFixtures 'manifest-1.0.0.sig'
    $payload1 = Join-Path $updateFixtures 'demo-1.0.0-windows-x86_64.zip'
    $manifest2 = Join-Path $updateFixtures 'manifest-2.0.0.json'
    $sig2 = Join-Path $updateFixtures 'manifest-2.0.0.sig'
    $payload2 = Join-Path $updateFixtures 'demo-2.0.0-windows-x86_64.zip'
    $updateRoot = Join-Path $work 'update-root'

    $verifyOut = (& $Auro update verify $manifest1 --signature $sig1 --pubkey $pubkey) -join "`n"
    if ($LASTEXITCODE -ne 0 -or $verifyOut -notmatch 'verified demo 1\.0\.0 windows-x86_64') { throw 'Windows update verify failed' }

    $tamperedManifest = Join-Path $work 'tampered-manifest.json'
    (Get-Content -LiteralPath $manifest1 -Raw).Replace('"version":"1.0.0"', '"version":"9.9.9"') | Set-Content -LiteralPath $tamperedManifest -NoNewline -Encoding Ascii
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $tamperedOut = & $Auro update verify $tamperedManifest --signature $sig1 --pubkey $pubkey 2>&1
        $tamperedExit = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $prevEap
    }
    if ($tamperedExit -eq 0 -or ($tamperedOut -join "`n") -notmatch 'invalid manifest signature') {
        throw "Tampered manifest was not rejected: exit=$tamperedExit out=$($tamperedOut -join ' ')"
    }

    $install1 = (& $Auro update install $updateRoot --manifest $manifest1 --signature $sig1 --pubkey $pubkey --artifact 'demo-1.0.0-windows-x86_64.zip' --payload $payload1) -join "`n"
    if ($LASTEXITCODE -ne 0 -or $install1 -notmatch 'installed 1\.0\.0') { throw 'Windows update install v1 failed' }

    $install2 = (& $Auro update install $updateRoot --manifest $manifest2 --signature $sig2 --pubkey $pubkey --artifact 'demo-2.0.0-windows-x86_64.zip' --payload $payload2) -join "`n"
    if ($LASTEXITCODE -ne 0 -or $install2 -notmatch 'installed 2\.0\.0') { throw 'Windows update install v2 failed' }

    $status2 = (& $Auro update status $updateRoot --pubkey $pubkey) -join "`n"
    if ($LASTEXITCODE -ne 0 -or $status2 -notmatch 'active=2\.0\.0 previous=1\.0\.0') { throw 'Windows update status v2 failed' }

    $rollbackOut = (& $Auro update rollback $updateRoot) -join "`n"
    if ($LASTEXITCODE -ne 0 -or $rollbackOut -notmatch 'rolled back 2\.0\.0 -> 1\.0\.0') { throw 'Windows update rollback failed' }

    $status1 = (& $Auro update status $updateRoot --pubkey $pubkey) -join "`n"
    if ($LASTEXITCODE -ne 0 -or $status1 -notmatch 'active=1\.0\.0 previous=none') { throw 'Windows update status after rollback failed' }

    Write-Host 'PASS: REG-082 Windows auro update verifies, installs, reports, and rolls back signed releases'
} catch {
    foreach ($log in 'watch.out', 'watch.err') {
        $path = Join-Path $work $log
        if (Test-Path -LiteralPath $path) { Get-Content -LiteralPath $path }
    }
    throw
} finally {
    if ($watcher -and !$watcher.HasExited) { Stop-Process -Id $watcher.Id; $watcher.WaitForExit() }
    $env:PATH = $originalPath
    Pop-Location
    Remove-Item -LiteralPath $work -Recurse -Force
}
