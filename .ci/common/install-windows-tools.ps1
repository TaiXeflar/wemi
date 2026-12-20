# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


[CmdletBinding()]
param(
    [Parameter()]
    [switch]$TclTk,

    [Parameter()]
    [switch]$Everything,

    [Parameter()]
    [switch]$EverythingCli
)

$ErrorActionPreference = "Stop"

$RepositoryRoot = (
    Resolve-Path -LiteralPath (
        Join-Path $PSScriptRoot "..\.."
    )
).Path

Import-Module `
    (Join-Path $RepositoryRoot ".ci\common\winget-functions.psm1") `
    -Force

Test-Winget

if ($TclTk) {
    Write-Host "Installing Tcl/Tk..."
    Install-TclTk
}

if ($Everything) {
    Write-Host "Installing Everything..."
    Install-Everything
}

if ($EverythingCli) {
    Write-Host "Installing Everything CLI..."
    Install-ES
}
