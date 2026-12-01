$ErrorActionPreference = "Stop"

$SourceDir = Join-Path $PSScriptRoot "..\skills\prd-generator"
$TargetRoot = Join-Path $env:USERPROFILE ".gemini\config\skills"
$TargetDir = Join-Path $TargetRoot "prd-generator"

if (-not (Test-Path $SourceDir)) {
    Write-Error "Source skill folder not found: $SourceDir"
}

New-Item -ItemType Directory -Force -Path $TargetRoot | Out-Null
if (Test-Path $TargetDir) {
    Remove-Item -Recurse -Force $TargetDir
}

Copy-Item -Recurse -Force -Path $SourceDir -Destination $TargetDir
Write-Host "Installed prd-generator skill globally to: $TargetDir"
