$ErrorActionPreference = 'Stop'
$studioUrl = 'http://127.0.0.1:8080/'
$localAiDir = if ($env:AIVIDEO_LOCAL_AI_DIR) { $env:AIVIDEO_LOCAL_AI_DIR } else { 'D:\aivideo-local-ai' }

trap {
    Write-Host $_.Exception.Message -ForegroundColor Red
    $null = Read-Host 'Press Enter to close'
    exit 1
}

function Test-StudioReady {
    try {
        $request = [Net.HttpWebRequest]::Create($studioUrl)
        $request.Proxy = $null
        $request.Timeout = 2000
        $response = $request.GetResponse()
        try {
            return $response.StatusCode -eq [Net.HttpStatusCode]::OK
        } finally {
            $response.Dispose()
        }
    } catch {
        return $false
    }
}

$localRuntime = Join-Path $localAiDir 'runtime\llama-server.exe'
$localModel = Join-Path $localAiDir 'qwen2.5-1.5b-instruct-q4_k_m.gguf'
if (-not $env:AIVIDEO_LOCAL_MODEL -and (Test-Path -LiteralPath $localRuntime) -and (Test-Path -LiteralPath $localModel)) {
    $env:AIVIDEO_LOCAL_MODEL = 'qwen2.5-1.5b-instruct'
    $env:AIVIDEO_LOCAL_RUNTIME = 'llama.cpp'
    if (-not (Get-NetTCPConnection -LocalPort 11435 -State Listen -ErrorAction SilentlyContinue)) {
        Start-Process -FilePath $localRuntime -ArgumentList @(
            '-m', ('"{0}"' -f $localModel), '--alias', $env:AIVIDEO_LOCAL_MODEL,
            '--host', '127.0.0.1', '--port', '11435', '-c', '8192', '-t', '6'
        ) -WorkingDirectory $PSScriptRoot -WindowStyle Hidden
    }
}
if (Test-StudioReady) {
    Start-Process $studioUrl
    return
}
$python = (Get-Command python.exe -CommandType Application | Select-Object -First 1).Source
$server = Start-Process -FilePath $python -ArgumentList '-m uvicorn app:app --port 8080' `
    -WorkingDirectory $PSScriptRoot -NoNewWindow -PassThru

for ($attempt = 0; $attempt -lt 60; $attempt++) {
    if (Test-StudioReady) {
        Start-Process $studioUrl
        $server.WaitForExit()
        return
    }
    if ($server.HasExited) {
        throw "AI Video Studio exited with code $($server.ExitCode)."
    }
    Start-Sleep -Milliseconds 500
}

Write-Warning "AI Video Studio is still starting. Open $studioUrl when the server is ready."
$server.WaitForExit()
