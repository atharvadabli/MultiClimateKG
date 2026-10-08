param(
    [int]$Port = 8777,
    [string]$HostAddress = "127.0.0.1"
)

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
python .\evaluation_frontend\server.py --host $HostAddress --port $Port
