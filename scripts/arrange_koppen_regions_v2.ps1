param([string]$Root = "climatekg\runtime\india_koppen\regions")

$repo = (Get-Location).Path
$rootPath = Join-Path $repo $Root
New-Item -ItemType Directory -Force -Path $rootPath | Out-Null

function Link-Folder([string]$link, [string]$target) {
  if (-not (Test-Path -LiteralPath $link)) {
    New-Item -ItemType Junction -Path $link -Target ((Resolve-Path -LiteralPath $target).Path) | Out-Null
  }
}

function Write-IfMissing([string]$path, [string]$text) {
  if (-not (Test-Path -LiteralPath $path)) { Set-Content -LiteralPath $path -Value $text -Encoding UTF8 }
}

$indexed = @{
  "IN_BSH_SEMI_ARID" = @{ literature = "climatekg\runtime\india_koppen\literature\IN_BSH_SEMI_ARID"; graph = "climatekg\runtime\india_koppen\graphs\IN_BSH_SEMI_ARID"; frontend = "bsh_frontend"; external = "bsh_runs" }
  "IN_CWA_HUMID_SUBTROPICAL" = @{ literature = "climatekg\runtime\india_koppen\literature\IN_CWA_HUMID_SUBTROPICAL"; graph = "climatekg\runtime\india_koppen\graphs\IN_CWA_HUMID_SUBTROPICAL"; frontend = "cwa_frontend"; external = $null }
}

foreach ($region in $indexed.Keys) {
  $base = Join-Path $rootPath $region
  New-Item -ItemType Directory -Force -Path $base, (Join-Path $base "runs") | Out-Null
  Link-Folder (Join-Path $base "literature") $indexed[$region].literature
  Link-Folder (Join-Path $base "graph") $indexed[$region].graph
  Link-Folder (Join-Path $base "evaluation") (Join-Path $indexed[$region].graph "evaluation")
  Link-Folder (Join-Path $base "frontend") $indexed[$region].frontend
  Link-Folder (Join-Path $base "runs\indexed_runs") (Join-Path $indexed[$region].graph "evaluation\runs")
  if ($indexed[$region].external) { Link-Folder (Join-Path $base "runs\matrix_runs") $indexed[$region].external }
  Write-IfMissing (Join-Path $base "README.md") "# $region`n`nContains literature, graph, evaluation, runs, and frontend views. Large indexed folders are junctions to the canonical project locations.`n"
}

$pending = @{ "IN_AW_TROPICAL_SAVANNA" = "Aw"; "IN_BWH_HOT_DESERT" = "BWh" }
foreach ($region in $pending.Keys) {
  $base = Join-Path $rootPath $region
  New-Item -ItemType Directory -Force -Path $base, (Join-Path $base "graph"), (Join-Path $base "runs"), (Join-Path $base "frontend") | Out-Null
  Link-Folder (Join-Path $base "literature") (Join-Path $repo "climatekg\runtime\india_koppen\literature\$region")
  Copy-Item -LiteralPath (Join-Path $repo "climatekg\runtime\india_koppen\evaluation\region_sheets\$region.json") -Destination (Join-Path $base "evaluation_queries.json") -Force
  Write-IfMissing (Join-Path $base "graph\README.md") "# $region`n`nKoppen class: $($pending[$region])`n`nSTATUS: not indexed yet.`n"
  Write-IfMissing (Join-Path $base "runs\README.md") "# $region runs`n`nNo query runs until the graph is indexed.`n"
  Write-IfMissing (Join-Path $base "frontend\README.md") "# $region frontend`n`nAdd the response frontend after the first query run.`n"
  Write-IfMissing (Join-Path $base "README.md") "# $region`n`nKoppen class: $($pending[$region])`n`nLiterature candidates and the pending evaluation sheet are ready. Indexing and response evaluation are pending.`n"
}

Write-IfMissing (Join-Path $rootPath "README.md") "# India Koppen region folders`n`nEach folder contains literature, graph, evaluation, runs, and frontend. Indexed-region folders use junctions to avoid duplicating large graph stores. Aw and BWh are prepared but pending indexing.`n"
Write-Output "Organized regions under $rootPath"
