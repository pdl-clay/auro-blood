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
