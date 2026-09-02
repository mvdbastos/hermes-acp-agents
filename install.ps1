[CmdletBinding()]
param(
    [switch]$Link,
    [switch]$IncludeBundled,
    [string]$HermesHome
)

$ErrorActionPreference = 'Stop'

$resolvedHermesHome = if ($HermesHome) {
    [System.IO.Path]::GetFullPath($HermesHome)
} elseif ($env:HERMES_HOME) {
    [System.IO.Path]::GetFullPath($env:HERMES_HOME)
} else {
    [System.IO.Path]::GetFullPath((Join-Path $env:USERPROFILE '.hermes'))
}

$sourceRoot = Join-Path $PSScriptRoot 'providers'
$targetRoot = Join-Path $resolvedHermesHome 'plugins\model-providers'
New-Item -ItemType Directory -Path $targetRoot -Force | Out-Null

Get-ChildItem -LiteralPath $sourceRoot -Directory | Sort-Object Name | ForEach-Object {
    $providerName = $_.Name
    if ($providerName -eq 'copilot-acp' -and -not $IncludeBundled) {
        Write-Output 'skip: copilot-acp is bundled with current Hermes (-IncludeBundled to install the reference profile)'
        return
    }

    $destination = Join-Path $targetRoot $providerName
    if (Test-Path -LiteralPath $destination) {
        Write-Warning "skip: $destination already exists (remove it explicitly before reinstalling)"
        return
    }

    if ($Link) {
        New-Item -ItemType SymbolicLink -Path $destination -Target $_.FullName | Out-Null
        Write-Output "linked $providerName -> $destination"
    } else {
        Copy-Item -LiteralPath $_.FullName -Destination $destination -Recurse
        Write-Output "copied $providerName -> $destination"
    }
}

Write-Output 'Done. Restart Hermes so provider discovery runs in a fresh process.'
