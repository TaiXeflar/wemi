

# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


function init-modules {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)]
        [string]$InstallPrefix
    )

    $ErrorActionPreference = "Stop"

    $installRoot = (Resolve-Path -LiteralPath $InstallPrefix).Path

    $tclsh = Get-Command tclsh.exe -ErrorAction Stop
    $tclBin = Split-Path -Path $tclsh.Source -Parent

    $env:Path = "$installRoot\bin;$tclBin;$env:Path"

    Remove-Item Env:MODULES_CMD -ErrorAction SilentlyContinue
    Remove-Item Env:MODULESHOME -ErrorAction SilentlyContinue
    Remove-Item Env:MODULEPATH -ErrorAction SilentlyContinue
    Remove-Item Env:LOADEDMODULES -ErrorAction SilentlyContinue

    . "$installRoot\init\pwsh.ps1"
}

Export-ModuleMember -Function init-modules
