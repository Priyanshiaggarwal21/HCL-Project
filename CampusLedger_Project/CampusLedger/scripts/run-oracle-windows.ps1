# Requires Docker Desktop running Linux containers. No GitHub account needed.
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$name = 'campusledger-oracle-' + [guid]::NewGuid().ToString('N').Substring(0,12)
$log = Join-Path (Get-Location) 'evidence/oracle-native.txt'
function Invoke-Docker { & docker @args; if ($LASTEXITCODE -ne 0) { throw "Docker command failed: $args" } }
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { throw 'Install Docker Desktop and start it first.' }
Invoke-Docker info --format '{{.OSType}}'
New-Item -ItemType Directory -Force evidence | Out-Null
Remove-Item $log -ErrorAction SilentlyContinue
try {
  Invoke-Docker run -d --name $name -e ORACLE_PASSWORD=TemporarySysPass123 -e APP_USER=campusledger -e APP_USER_PASSWORD=TemporaryAppPass123 gvenzl/oracle-free:23.26.3-faststart
  $ready = $false
  for ($i=0; $i -lt 120; $i++) {
    & docker exec $name healthcheck.sh *> $null
    if ($LASTEXITCODE -eq 0) { $ready=$true; break }
    Start-Sleep -Seconds 5
  }
  if (-not $ready) { & docker logs $name; throw 'Oracle did not become ready.' }
  Invoke-Docker cp sql "${name}:/tmp/campusledger-sql"
  & docker exec -i $name sqlplus -L -s 'campusledger/TemporaryAppPass123@//localhost:1521/FREEPDB1' '@/tmp/campusledger-sql/run_all.sql' | Tee-Object -FilePath $log
  if ($LASTEXITCODE -ne 0 -or -not (Select-String -Path $log -SimpleMatch 'CAMPUSLEDGER_ORACLE_ALL_CHECKS_PASSED' -Quiet)) { throw 'Oracle acceptance failed; inspect evidence log.' }
  Write-Host "Native Oracle acceptance passed: $log"
} finally { & docker rm -f $name *> $null }
