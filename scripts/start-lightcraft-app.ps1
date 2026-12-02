# Starts the LightCraft desktop app with the JSON-lines control channel
# that the OpenCode MCP server connects to (mcp --connect 127.0.0.1:7980).
# Idempotent: does nothing when the app is already listening. Windows.
param([int]$Port = 7980)

$ErrorActionPreference = 'Stop'

$appDirs = @(
    (Join-Path $env:LOCALAPPDATA 'Programs\ArtCraft\LightCraft'),
    (Join-Path $env:ProgramFiles 'LightCraft')
)
if ($env:LIGHTCRAFT_APPDIR) { $appDirs = @($env:LIGHTCRAFT_APPDIR) }
$appDir = $null
foreach ($dir in $appDirs) {
    if (Test-Path -LiteralPath (Join-Path $dir 'lightcraft.exe')) { $appDir = $dir; break }
}
if (-not $appDir) { $appDir = $appDirs[0] }
$app = Join-Path $appDir 'lightcraft.exe'
if ($env:LIGHTCRAFT_APP) { $app = $env:LIGHTCRAFT_APP }

$lib = Join-Path $env:USERPROFILE 'Pictures\LightCraft Library'
if ($env:LIGHTCRAFT_LIBRARY) { $lib = $env:LIGHTCRAFT_LIBRARY }

function Test-ControlPort {
    param([int]$P)
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $iar = $client.BeginConnect('127.0.0.1', $P, $null, $null)
        $completed = $iar.AsyncWaitHandle.WaitOne(250, $false)
        if (-not $completed) { return $false }
        try {
            $client.EndConnect($iar)   # throws SocketException if not actually connected
            return $true
        } catch {
            return $false
        }
    } catch {
        return $false
    } finally {
        $client.Dispose()
    }
}

if (-not (Test-Path -LiteralPath $app)) {
    throw "LightCraft app not found: $app (set LIGHTCRAFT_APP or LIGHTCRAFT_APPDIR)"
}
if (-not (Test-Path -LiteralPath $lib)) {
    Write-Output "LightCraft library not found (will be created by app): $lib"
}

$app = (Resolve-Path -LiteralPath $app).ProviderPath
if (Test-Path -LiteralPath $lib) { $lib = (Resolve-Path -LiteralPath $lib).ProviderPath }

if (Test-ControlPort $Port) {
    Write-Output "LightCraft control channel already listening on 127.0.0.1:$Port"
    exit 0
}

$existing = $null
if ($IsWindows -or ($env:OS -eq 'Windows_NT') -or (-not (Test-Path Variable:IsWindows))) {
    try {
        $existing = Get-CimInstance Win32_Process -Filter "name = 'lightcraft.exe'" |
            Where-Object { $_.CommandLine -match '--control' } |
            Select-Object -First 1
    } catch { $existing = $null }
}
if ($existing) {
    Write-Output "LightCraft app is running (pid $($existing.ProcessId)) but port $Port is not open yet"
    exit 0
}

# Windows PowerShell 5.1 `Start-Process -ArgumentList` does NOT quote array
# elements containing spaces. `$lib` = ...\Pictures\LightCraft Library (space!).
# Keep an explicit quoted element. On PowerShell 7.3+ you can instead use
# `-ArgumentList @('--library', $lib, '--control', "$Port") -Native`.
# `$lib` must NOT end with a backslash inside quotes; we normalized with Resolve-Path.
$arguments = @('--library', ('"' + $lib + '"'), '--control', "$Port")

$proc = $null
try {
    $proc = Start-Process -FilePath $app -ArgumentList $arguments -PassThru -WindowStyle Hidden
    for ($i = 0; $i -lt 80; $i++) {
        Start-Sleep -Milliseconds 500
        if (Test-ControlPort $Port) {
            Write-Output "LightCraft started (pid $($proc.Id)), control channel ready on 127.0.0.1:$Port"
            exit 0
        }
    }
    throw "LightCraft did not open the control port $Port within 40 seconds (pid $($proc.Id))"
} catch {
    if ($proc -and -not $proc.HasExited) { try { $proc.Kill() } catch {} }
    throw
}
