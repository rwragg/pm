$ErrorActionPreference = "Stop"

function Assert-DockerOk {
    param([string]$Step)
    if ($LASTEXITCODE -ne 0) {
        throw "Docker failed during: $Step (exit $LASTEXITCODE)"
    }
}

$Name = "pm-app"

docker info 2>$null | Out-Null
Assert-DockerOk "docker info (is Docker Desktop running?)"

$existing = docker ps -a --format "{{.Names}}" | Where-Object { $_ -eq $Name }
if ($existing) {
    docker rm -f $Name | Out-Null
    Assert-DockerOk "docker rm"
    Write-Host "Stopped and removed $Name"
} else {
    Write-Host "$Name is not running"
}
