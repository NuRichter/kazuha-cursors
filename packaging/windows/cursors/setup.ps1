# Kazuha cursors for Windows. Installs for the current user, no admin rights needed.
#
#   setup.ps1              install, pointer size 64
#   setup.ps1 -Size 96     install with a bigger pointer (32 to 256)
#   setup.ps1 -Uninstall   put the previous pointers back

param(
    [ValidateRange(32, 256)][int]$Size = 64,
    [switch]$Uninstall,
    [string]$Target = (Join-Path $env:LOCALAPPDATA 'Cursors\Kazuha')
)

$ErrorActionPreference = 'Stop'
$Scheme = 'Kazuha'
$RegPath = 'HKCU:\Control Panel\Cursors'
$Backup = Join-Path $Target 'previous-cursors.json'

# Windows name for each pointer, in the order a saved scheme expects.
$Roles = [ordered]@{
    Arrow       = '01 Normal'
    Help        = '02 Help'
    AppStarting = '03 Working'
    Wait        = '04 Busy'
    Crosshair   = '05 Precision'
    IBeam       = '06 Text'
    NWPen       = '07 Handwriting'
    No          = '08 Unavailable'
    SizeNS      = '09 Vertical'
    SizeWE      = '10 Horizontal'
    SizeNWSE    = '11 Diagonal 1'
    SizeNESW    = '12 Diagonal 2'
    SizeAll     = '13 Move'
    UpArrow     = '14 Alternate'
    Hand        = '15 Link'
    Pin         = '16 Extra'
    Person      = '16 Extra'
}

function Update-Pointer([int]$Base) {
    $signature = '[DllImport("user32.dll", SetLastError = true)] public static extern bool SystemParametersInfo(uint action, uint param, IntPtr value, uint flags)' + [char]59
    Add-Type -Namespace KazuhaCursors -Name Native -MemberDefinition $signature
    [void][KazuhaCursors.Native]::SystemParametersInfo(0x2029, 0, [IntPtr]$Base, 3)
    if (-not [KazuhaCursors.Native]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 2)) {
        Write-Warning 'Windows did not reload the pointers. Sign out and back in to see them.'
    }
}

if ($Uninstall) {
    if (-not (Test-Path $Backup)) {
        Write-Host ''
        Write-Host '  There is nothing to undo. Kazuha is not installed.'
        Write-Host ''
        return
    }
    $old = Get-Content $Backup -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($role in $Roles.Keys) {
        $value = $old.roles.$role
        if ($null -eq $value) {
            Remove-ItemProperty $RegPath -Name $role -ErrorAction SilentlyContinue
        }
        else {
            Set-ItemProperty $RegPath -Name $role -Value $value -Type ExpandString
        }
    }
    Set-ItemProperty $RegPath -Name '(default)' -Value ([string]$old.scheme)
    Remove-ItemProperty "$RegPath\Schemes" -Name $Scheme -ErrorAction SilentlyContinue
    $oldSize = if ($null -eq $old.size) { 32 } else { [int]$old.size }
    Update-Pointer $oldSize
    # A value that was not there before should not be there afterwards.
    foreach ($pair in @(@('Scheme Source', $old.source), @('CursorBaseSize', $old.size))) {
        if ($null -eq $pair[1]) {
            Remove-ItemProperty $RegPath -Name $pair[0] -ErrorAction SilentlyContinue
        }
        else {
            Set-ItemProperty $RegPath -Name $pair[0] -Value ([int]$pair[1]) -Type DWord
        }
    }
    foreach ($file in ($Roles.Values | Select-Object -Unique)) {
        Remove-Item (Join-Path $Target "$file.ani") -Force -ErrorAction SilentlyContinue
    }
    Remove-Item $Backup -Force
    Write-Host ''
    Write-Host '  Done. Your old pointers are back.'
    Write-Host ''
    return
}

New-Item -ItemType Directory -Force $Target | Out-Null

# Keep the first backup. A second install must not save our own pointers as the old ones.
if (-not (Test-Path $Backup)) {
    $key = Get-Item $RegPath
    $previous = @{}
    foreach ($role in $Roles.Keys) {
        $previous[$role] = $key.GetValue($role, $null, 'DoNotExpandEnvironmentNames')
    }
    @{
        scheme = [string]$key.GetValue('')
        source = $key.GetValue('Scheme Source')
        size   = $key.GetValue('CursorBaseSize')
        roles  = $previous
    } | ConvertTo-Json | Set-Content $Backup -Encoding UTF8
}

Copy-Item (Join-Path $PSScriptRoot '*.ani') $Target -Force

$paths = foreach ($role in $Roles.Keys) {
    $path = Join-Path $Target ($Roles[$role] + '.ani')
    if (-not (Test-Path $path)) {
        throw "This file is missing: $path"
    }
    Set-ItemProperty $RegPath -Name $role -Value $path -Type ExpandString
    $path
}

if (-not (Test-Path "$RegPath\Schemes")) {
    New-Item "$RegPath\Schemes" | Out-Null
}
Set-ItemProperty "$RegPath\Schemes" -Name $Scheme -Value ($paths -join ',') -Type ExpandString
Set-ItemProperty $RegPath -Name '(default)' -Value $Scheme
Set-ItemProperty $RegPath -Name 'Scheme Source' -Value 1 -Type DWord
Set-ItemProperty $RegPath -Name 'CursorBaseSize' -Value $Size -Type DWord
Update-Pointer $Size

Write-Host ''
Write-Host "  Done. Kazuha is your pointer now (size $Size)."
Write-Host '  Changed your mind? Double click Uninstall in this folder:'
Write-Host "  $(Split-Path $PSScriptRoot)"
Write-Host ''
