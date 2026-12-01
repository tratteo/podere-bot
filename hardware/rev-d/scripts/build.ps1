<#
.SYNOPSIS
    Export del progetto KiCad della scheda PodereBot IO, revisione D.

.DESCRIPTION
    Wrapper attorno a kicad-cli. Senza parametri non fa niente: dire cosa serve.
    Scrive solo dentro hardware/rev-d: i report in rev-d/build (ignorato da git), i disegni in
    rev-d/diagrams, i file per la fabbrica in rev-d/fab e il modello 3D in rev-d/case.
    Le revisioni A, B e C (hardware/kicad, hardware/fab, hardware/case, hardware/rev-b, hardware/rev-c) non
    vengono toccate.

    Ordine completo, un passo pesante alla volta:
      -Erc -Netlist   schema verificato e netlist per layout.py
      layout.py       posizionamento (Python di KiCad)
      route.py        piste (Python di KiCad)
      -Drc -Gerbers -Svg -Step -Bom

    La revisione D e' a due strati: i Gerber non hanno In1.Cu e In2.Cu.

.EXAMPLE
    pwsh hardware/rev-d/scripts/build.ps1 -Erc -Netlist

.EXAMPLE
    pwsh hardware/rev-d/scripts/build.ps1 -Drc -Gerbers
#>
[CmdletBinding()]
param(
    [switch]$Erc,
    [switch]$Netlist,
    [switch]$Drc,
    [switch]$Svg,
    [switch]$Gerbers,
    [switch]$Step,
    [switch]$Bom,
    [switch]$All
)

$ErrorActionPreference = 'Stop'

$rev = Split-Path $PSScriptRoot -Parent
$kicadDir = Join-Path $rev 'kicad'
$schematic = Join-Path $kicadDir 'poderebot-io.kicad_sch'
$board = Join-Path $kicadDir 'poderebot-io.kicad_pcb'
$diagrams = Join-Path $rev 'diagrams'
$buildDir = Join-Path $rev 'build'
$fabDir = Join-Path $rev 'fab'
$caseDir = Join-Path $rev 'case'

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
    $Erc = $Netlist = $Drc = $Svg = $Gerbers = $Step = $Bom = $true
}

if (-not ($Erc -or $Netlist -or $Drc -or $Svg -or $Gerbers -or $Step -or $Bom)) {
    Write-Host 'Nessuna azione richiesta. Usare -All oppure -Erc, -Netlist, -Drc, -Svg, -Gerbers, -Step, -Bom.' -ForegroundColor Yellow
    exit 0
}

if ($Erc -or $Netlist -or $Svg -or $Bom) { Assert-File $schematic }
if ($Drc -or $Svg -or $Gerbers -or $Step) { Assert-File $board }

if ($Erc) {
    Invoke-KicadCli @('sch', 'erc', '--severity-all', '--exit-code-violations',
        '--output', (Join-Path $buildDir 'erc.rpt'), $schematic)
}

if ($Netlist) {
    Invoke-KicadCli @('sch', 'export', 'netlist', '--output', (Join-Path $buildDir 'netlist.net'), $schematic)
    & python (Join-Path $PSScriptRoot 'netlist_table.py') (Join-Path $buildDir 'netlist.net') (Join-Path $rev 'netlist.md')
}

if ($Drc) {
    # solo gli errori fermano lo script; il rapporto completo (con gli avvisi) resta in build/
    Invoke-KicadCli @('pcb', 'drc', '--severity-all', '--schematic-parity',
        '--output', (Join-Path $buildDir 'drc.rpt'), $board)
    Invoke-KicadCli @('pcb', 'drc', '--severity-error', '--schematic-parity', '--exit-code-violations',
        '--output', (Join-Path $buildDir 'drc-errors.rpt'), $board)
}

if ($Svg) {
    Invoke-KicadCli @('sch', 'export', 'svg', '--output', (Join-Path $diagrams 'schematic'), $schematic)
    Invoke-KicadCli @('pcb', 'export', 'svg', '--mode-single', '--fit-page-to-board', '--black-and-white',
        '--layers', 'F.Cu,F.Silkscreen,Edge.Cuts',
        '--output', (Join-Path $diagrams 'board.svg'), $board)
    Invoke-KicadCli @('pcb', 'export', 'svg', '--mode-single', '--fit-page-to-board', '--black-and-white',
        '--layers', 'B.Cu,B.Silkscreen,Edge.Cuts',
        '--output', (Join-Path $diagrams 'board-bottom.svg'), $board)
}

if ($Gerbers) {
    $gerberDir = Join-Path $fabDir 'gerber'
    if (Test-Path $gerberDir) { Remove-Item -Recurse -Force $gerberDir }
    New-Item -ItemType Directory -Force -Path $gerberDir | Out-Null
    # F.Paste e B.Paste servono a JLCPCB per lo stencil del montaggio SMD (R1-R8 stanno sul lato B)
    Invoke-KicadCli @('pcb', 'export', 'gerbers', '--subtract-soldermask',
        '--layers', 'F.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,F.Paste,B.Paste,Edge.Cuts',
        '--output', $gerberDir, $board)
    Invoke-KicadCli @('pcb', 'export', 'drill', '--excellon-separate-th',
        '--generate-map', '--map-format', 'gerberx2',
        '--output', $gerberDir, $board)
    # le mappe dei fori (*-drl_map.gbr) stanno fuori dal contorno, accanto all'origine: JLCPCB le
    # legge come parte del progetto e misura la scheda 80 x 70 invece di 80 x 60. Restano in
    # fab/gerber per chi guarda i fori, ma non entrano nello zip.
    $zipFiles = Get-ChildItem $gerberDir -File | Where-Object { $_.Name -notmatch '-drl_map\.gbr$|\.gbrjob$' }
    # i componenti DNP (R9) non vanno nel file di posizionamento: chi monta li salterebbe solo
    # se lo sapesse
    Invoke-KicadCli @('pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--side', 'both', '--exclude-dnp',
        '--output', (Join-Path $fabDir 'cpl.csv'), $board)
    $zip = Join-Path $fabDir 'poderebot-io-revD.zip'
    if (Test-Path $zip) { Remove-Item -Force $zip }
    Compress-Archive -Path $zipFiles.FullName -DestinationPath $zip
    Write-Host "zip: $zip" -ForegroundColor DarkGray
}

if ($Step) {
    Invoke-KicadCli @('pcb', 'export', 'step', '--force',
        '--output', (Join-Path $caseDir 'poderebot-io.step'), $board)
}

if ($Bom) {
    # DNP fa parte del raggruppamento: R9 (DNP) e R13 (montata) hanno lo stesso valore, footprint e
    # MPN, e senza DNP finivano sulla stessa riga marcata DNP, cosi' R13 spariva dal montaggio
    Invoke-KicadCli @('sch', 'export', 'bom',
        '--fields', 'Reference,Value,Footprint,MPN,Manufacturer,QUANTITY,DNP',
        '--labels', 'Refs,Value,Footprint,MPN,Manufacturer,Qty,DNP',
        '--group-by', 'Value,Footprint,MPN,DNP',
        '--output', (Join-Path $fabDir 'bom.csv'), $schematic)
}

Write-Host 'Fatto.' -ForegroundColor Green
