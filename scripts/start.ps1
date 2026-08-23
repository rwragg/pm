$ErrorActionPreference = "Stop"

function Assert-DockerOk {
    param([string]$Step)
    if ($LASTEXITCODE -ne 0) {
        throw "Docker failed during: $Step (exit $LASTEXITCODE)"
    }
}

$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$Image = "pm-app"
$Name = "pm-app"
$Port = 8000

Set-Location $Root

docker info 2>$null | Out-Null
Assert-DockerOk "docker info (is Docker Desktop running?)"

docker build -t $Image .
Assert-DockerOk "docker build"

$existing = docker ps -a --format "{{.Names}}" | Where-Object { $_ -eq $Name }
if ($existing) {
    docker rm -f $Name | Out-Null
    Assert-DockerOk "docker rm"
}

$runArgs = @("run", "-d", "--name", $Name, "-p", "${Port}:8000")
$envFile = Join-Path $Root ".env"
if (Test-Path $envFile) {
    $runArgs += @("--env-file", $envFile)
}
$runArgs += $Image

docker @runArgs
Assert-DockerOk "docker run"

Write-Host "Started $Name on http://127.0.0.1:$Port"
