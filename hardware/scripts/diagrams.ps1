<#
.SYNOPSIS
    Rigenera gli SVG dei diagrammi a blocchi dal sorgente Graphviz.

.DESCRIPTION
    Ogni file .dot in hardware/docs/diagrams diventa un .svg con lo stesso nome.
    Graphviz puo non essere nel PATH: lo si cerca nelle cartelle di installazione.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

$diagrams = Join-Path (Split-Path $PSScriptRoot -Parent) 'docs\diagrams'

function Find-Dot {
    $onPath = Get-Command dot -ErrorAction SilentlyContinue
    if ($onPath) { return $onPath.Source }

    $roots = @(
        (Join-Path $env:ProgramFiles 'Graphviz'),
        (Join-Path $env:LOCALAPPDATA 'Programs\Graphviz')
    ) | Where-Object { $_ -and (Test-Path $_) }

    foreach ($root in $roots) {
        $found = Get-ChildItem $root -Recurse -Filter 'dot.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($found) { return $found.FullName }
    }

    throw 'dot.exe non trovato. Installa Graphviz oppure aggiungilo al PATH.'
}

$dot = Find-Dot
Write-Host "dot: $dot" -ForegroundColor DarkGray

$sources = Get-ChildItem $diagrams -Filter '*.dot'
if (-not $sources) {
    Write-Host "Nessun sorgente .dot in $diagrams" -ForegroundColor Yellow
    exit 0
}

foreach ($source in $sources) {
    $target = [IO.Path]::ChangeExtension($source.FullName, '.svg')
    Write-Host "> $($source.Name) -> $([IO.Path]::GetFileName($target))" -ForegroundColor DarkGray
    & $dot -Tsvg $source.FullName -o $target
    if ($LASTEXITCODE -ne 0) {
        throw "dot ha restituito $LASTEXITCODE su $($source.Name)"
    }
}

Write-Host 'Fatto.' -ForegroundColor Green
