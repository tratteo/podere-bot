<#
.SYNOPSIS
    Export del progetto KiCad della scheda PodereBot.

.DESCRIPTION
    Wrapper attorno a kicad-cli. Senza parametri non fa niente: dire cosa serve.
    I report finiscono in hardware/rev-a/build, gli artefatti da guardare in hardware/rev-a/diagrams,
    i file per la fabbrica in hardware/rev-a/fab e il modello 3D in hardware/rev-a/case.

.EXAMPLE
    pwsh hardware/rev-a/scripts/build.ps1 -All

.EXAMPLE
    pwsh hardware/rev-a/scripts/build.ps1 -Gerbers -Bom
#>
[CmdletBinding()]
param(
    [switch]$Erc,
    [switch]$Drc,
    [switch]$Svg,
    [switch]$Gerbers,
    [switch]$Step,
    [switch]$Bom,
    [switch]$All
)

$ErrorActionPreference = 'Stop'

$hardware = Split-Path $PSScriptRoot -Parent
$kicadDir = Join-Path $hardware 'kicad'
$schematic = Join-Path $kicadDir 'poderebot-io.kicad_sch'
$board = Join-Path $kicadDir 'poderebot-io.kicad_pcb'
$diagrams = Join-Path $hardware 'diagrams'
$buildDir = Join-Path $hardware 'build'
$fabDir = Join-Path $hardware 'fab'
$caseDir = Join-Path $hardware 'case'

function Find-KicadCli {
    $onPath = Get-Command kicad-cli -ErrorAction SilentlyContinue
    if ($onPath) { return $onPath.Source }

    $roots = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\KiCad'),
        (Join-Path $env:ProgramFiles 'KiCad'),
        (Join-Path ${env:ProgramFiles(x86)} 'KiCad')
    ) | Where-Object { $_ -and (Test-Path $_) }

    $found = foreach ($root in $roots) {
        Get-ChildItem $root -Recurse -Filter 'kicad-cli.exe' -ErrorAction SilentlyContinue |
            Sort-Object FullName -Descending |
            Select-Object -First 1
    }

    if (-not $found) {
        throw 'kicad-cli non trovato. Installa KiCad 10 oppure aggiungilo al PATH.'
    }
    return ($found | Select-Object -First 1).FullName
}

$kicadCli = Find-KicadCli
Write-Host "kicad-cli: $kicadCli" -ForegroundColor DarkGray

foreach ($dir in @($diagrams, $buildDir, $fabDir, $caseDir)) {
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
}

function Invoke-KicadCli {
    param([Parameter(Mandatory)][string[]]$Arguments)
    Write-Host "> kicad-cli $($Arguments -join ' ')" -ForegroundColor DarkGray
    & $script:kicadCli @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "kicad-cli ha restituito $LASTEXITCODE"
    }
}

function Assert-File {
    param([Parameter(Mandatory)][string]$Path)
    if (-not (Test-Path $Path)) {
        throw "File mancante: $Path"
    }
}

if ($All) {
    $Erc = $Drc = $Svg = $Gerbers = $Step = $Bom = $true
}

if (-not ($Erc -or $Drc -or $Svg -or $Gerbers -or $Step -or $Bom)) {
    Write-Host 'Nessuna azione richiesta. Usare -All oppure -Erc, -Drc, -Svg, -Gerbers, -Step, -Bom.' -ForegroundColor Yellow
    exit 0
}

if ($Erc -or $Svg -or $Bom) { Assert-File $schematic }
if ($Drc -or $Svg -or $Gerbers -or $Step) { Assert-File $board }

if ($Erc) {
    Invoke-KicadCli @('sch', 'erc', '--severity-all', '--exit-code-violations',
        '--output', (Join-Path $buildDir 'erc.rpt'), $schematic)
}

if ($Drc) {
    Invoke-KicadCli @('pcb', 'drc', '--severity-all', '--schematic-parity', '--exit-code-violations',
        '--output', (Join-Path $buildDir 'drc.rpt'), $board)
}

if ($Svg) {
    Invoke-KicadCli @('sch', 'export', 'svg', '--output', (Join-Path $diagrams 'schematic'), $schematic)
    Invoke-KicadCli @('pcb', 'export', 'svg', '--fit-page-to-board', '--black-and-white',
        '--layers', 'F.Cu,F.Silkscreen,Edge.Cuts',
        '--output', (Join-Path $diagrams 'board.svg'), $board)
    Invoke-KicadCli @('pcb', 'export', 'svg', '--fit-page-to-board', '--black-and-white',
        '--layers', 'B.Cu,B.Silkscreen,Edge.Cuts',
        '--output', (Join-Path $diagrams 'board-bottom.svg'), $board)
}

if ($Gerbers) {
    $gerberDir = Join-Path $fabDir 'gerber'
    New-Item -ItemType Directory -Force -Path $gerberDir | Out-Null
    Invoke-KicadCli @('pcb', 'export', 'gerbers',
        '--layers', 'F.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts',
        '--output', $gerberDir, $board)
    Invoke-KicadCli @('pcb', 'export', 'drill', '--excellon-separate-th',
        '--output', $gerberDir, $board)
    Invoke-KicadCli @('pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm',
        '--output', (Join-Path $fabDir 'cpl.csv'), $board)
}

if ($Step) {
    Invoke-KicadCli @('pcb', 'export', 'step', '--force',
        '--output', (Join-Path $caseDir 'poderebot-io.step'), $board)
}

if ($Bom) {
    Invoke-KicadCli @('sch', 'export', 'bom',
        '--fields', 'Reference,Value,Footprint,MPN,LCSC,QUANTITY,DNP',
        '--labels', 'Refs,Value,Footprint,MPN,LCSC,Qty,DNP',
        '--output', (Join-Path $fabDir 'bom.csv'), $schematic)
}

Write-Host 'Fatto.' -ForegroundColor Green
