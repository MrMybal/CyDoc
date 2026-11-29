param(
    [Parameter(Mandatory=$true)][string]$AppDirectory,
    [Parameter(Mandatory=$true)][string]$OutputDirectory,
    [Parameter(Mandatory=$true)][string]$EngineDirectory,
    [switch]$ReusePayload,
    [string]$Previous
)
$ErrorActionPreference = 'Stop'
$repository = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$python = Join-Path $repository 'studio/runtime/python/Scripts/python.exe'
$arguments = @((Join-Path $PSScriptRoot 'package-release.py'),'--payload',$AppDirectory,'--engine-dir',$EngineDirectory,'--out',$OutputDirectory)
if ($ReusePayload) { $arguments += '--reuse-payload' }
if ($Previous) { $arguments += @('--previous',$Previous) }
& $python @arguments
if ($LASTEXITCODE) { throw 'Native GitHub-mode release generation failed.' }
