
# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


function Show-Runner {
    [CmdletBinding()]
    param()

    $ErrorActionPreference = "Stop"

    Write-Host "Windows:"
    Get-ComputerInfo |
        Select-Object WindowsProductName, WindowsVersion, OsBuildNumber |
        Format-List

    Write-Host "PowerShell:"
    $PSVersionTable
    pwsh.exe --version

    Write-Host "uv:"
    uv --version
}

Export-ModuleMember -Function Show-Runner
