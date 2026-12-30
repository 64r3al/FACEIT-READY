# IVX FACEIT READY - READ ONLY. Compatible with Windows PowerShell 5.1 and PowerShell 7.
$ErrorActionPreference = 'Stop'

function Result([string]$status, [string]$detail) {
    return [ordered]@{
        status = $status
        detail = $detail
    }
}

function SafeCim([string]$ClassName, [string]$Namespace = 'root/cimv2') {
    try {
        return Get-CimInstance -ClassName $ClassName -Namespace $Namespace -ErrorAction Stop
    }
    catch {
        return $null
    }
}

$checks = [ordered]@{}
$system = [ordered]@{}

$os = SafeCim 'Win32_OperatingSystem'
$cpu = SafeCim 'Win32_Processor' | Select-Object -First 1
$board = SafeCim 'Win32_BaseBoard' | Select-Object -First 1
$bios = SafeCim 'Win32_BIOS' | Select-Object -First 1

$system.Computer = $env:COMPUTERNAME

$system.Windows = 'Unavailable'
if ($os) {
    $system.Windows = "$($os.Caption) $($os.Version) (Build $($os.BuildNumber))"
}

$system.CPU = 'Unavailable'
if ($cpu) {
    $system.CPU = [string]$cpu.Name
}

$system.Motherboard = 'Unavailable'
if ($board) {
    $system.Motherboard = "$($board.Manufacturer) $($board.Product)"
}

$system.BIOSVersion = 'Unavailable'
if ($bios) {
    $system.BIOSVersion = [string]($bios.SMBIOSBIOSVersion -join ', ')
}

$system.BIOSDate = 'Unavailable'
if ($bios) {
    $system.BIOSDate = [string]$bios.ReleaseDate
}

$fw = $null
try {
    $firmwareInfo = Get-ItemProperty -LiteralPath 'HKLM:\SYSTEM\CurrentControlSet\Control' -Name PEFirmwareType -ErrorAction Stop
    $fw = $firmwareInfo.PEFirmwareType
}
catch {
    $fw = $null
}

if ($fw -eq 2) {
    $checks['UEFI'] = Result 'PASS' 'Windows reports UEFI boot mode.'
}
elseif ($fw -eq 1) {
    $checks['UEFI'] = Result 'FAIL' 'Legacy BIOS boot mode. Do not convert disks or alter firmware without a verified recovery plan.'
}
else {
    $checks['UEFI'] = Result 'UNKNOWN' 'Could not verify firmware boot mode.'
}

try {
    $letter = $env:SystemDrive.TrimEnd(':')
    $part = Get-Partition -DriveLetter $letter -ErrorAction Stop | Select-Object -First 1
    $disk = Get-Disk -Number $part.DiskNumber -ErrorAction Stop
    $system.SystemDisk = "$($disk.FriendlyName) - $($disk.PartitionStyle)"

    if ($disk.PartitionStyle -eq 'GPT') {
        $checks['System disk layout'] = Result 'INFO' 'Windows system disk uses GPT. This is layout evidence, not independent proof of FACEIT eligibility.'
    }
    elseif ($disk.PartitionStyle -eq 'MBR') {
        $checks['System disk layout'] = Result 'WARN' 'Windows system disk uses MBR. Do not convert as part of this scan.'
    }
    else {
        $checks['System disk layout'] = Result 'UNKNOWN' "Partition style: $($disk.PartitionStyle)"
    }
}
catch {
    $checks['System disk layout'] = Result 'UNKNOWN' 'Could not identify system disk partition style.'
}

try {
    $secureBootEnabled = Confirm-SecureBootUEFI -ErrorAction Stop
    if ($secureBootEnabled) {
        $checks['Secure Boot'] = Result 'PASS' 'Secure Boot is enabled.'
    }
    else {
        $checks['Secure Boot'] = Result 'FAIL' 'Secure Boot is supported by this query but currently disabled.'
    }
}
catch {
    if ($fw -eq 1) {
        $checks['Secure Boot'] = Result 'FAIL' 'Legacy boot mode is active; Secure Boot is not active in this boot mode.'
    }
    else {
        $checks['Secure Boot'] = Result 'UNKNOWN' 'Windows could not read Secure Boot state, and Legacy boot was not positively established.'
    }
}

$tpm = $null
$tw = $null
try {
    $tpm = Get-Tpm -ErrorAction Stop
}
catch {
    $tpm = $null
}

try {
    $tw = Get-CimInstance -Namespace 'root/CIMV2/Security/MicrosoftTpm' -ClassName Win32_Tpm -ErrorAction Stop | Select-Object -First 1
}
catch {
    $tw = $null
}

$spec = ''
if ($tw) {
    $spec = [string]$tw.SpecVersion
}

if (-not $tpm) {
    $checks['TPM 2.0'] = Result 'UNKNOWN' 'Could not query TPM. Inspect tpm.msc.'
}
elseif (-not $tpm.TpmPresent) {
    $checks['TPM 2.0'] = Result 'FAIL' 'Windows reports no TPM. Firmware TPM may be disabled or unsupported.'
}
elseif ($spec -notmatch '(^|[,;\s])2\.0($|[,;\s])') {
    $checks['TPM 2.0'] = Result 'WARN' "TPM present; specification not positively verified as 2.0. Reported: $spec"
}
elseif (-not $tpm.TpmReady) {
    $checks['TPM 2.0'] = Result 'WARN' 'TPM 2.0 is present but Windows reports it is not ready.'
}
else {
    $checks['TPM 2.0'] = Result 'PASS' "TPM 2.0 is present and Windows reports it ready. Specification: $spec"
}

$checks['TPM Attestation'] = Result 'UNKNOWN' 'Check Attestation status in tpm.msc. Get-Tpm readiness does not prove attestation readiness.'
$checks['TPM Storage'] = Result 'UNKNOWN' 'Check Storage status in tpm.msc. Get-Tpm readiness does not prove storage readiness.'

if ($cpu -and $cpu.VirtualizationFirmwareEnabled -eq $true) {
    $checks['CPU virtualization'] = Result 'PASS' 'CPU virtualization is enabled. This does not prove IOMMU.'
}
elseif ($cpu -and $cpu.VirtualizationFirmwareEnabled -eq $false) {
    $checks['CPU virtualization'] = Result 'WARN' 'CPU virtualization is disabled; distinct from IOMMU.'
}
else {
    $checks['CPU virtualization'] = Result 'UNKNOWN' 'Could not verify CPU virtualization firmware state.'
}

$dg = SafeCim 'Win32_DeviceGuard' 'root/Microsoft/Windows/DeviceGuard' | Select-Object -First 1

if (-not $dg) {
    $checks['VBS'] = Result 'UNKNOWN' 'Device Guard status unavailable.'
}
elseif ([int]$dg.VirtualizationBasedSecurityStatus -eq 2) {
    $checks['VBS'] = Result 'PASS' 'VBS is running.'
}
elseif ([int]$dg.VirtualizationBasedSecurityStatus -eq 1) {
    $checks['VBS'] = Result 'WARN' 'VBS enabled/configured but not running.'
}
elseif ([int]$dg.VirtualizationBasedSecurityStatus -eq 0) {
    $checks['VBS'] = Result 'WARN' 'VBS is reported disabled.'
}
else {
    $checks['VBS'] = Result 'UNKNOWN' 'Unrecognized VBS status.'
}

$running = @()
$configured = @()
if ($dg) {
    $running = @($dg.SecurityServicesRunning | ForEach-Object { [int]$_ })
    $configured = @($dg.SecurityServicesConfigured | ForEach-Object { [int]$_ })
}

if ($running -contains 2) {
    $checks['Memory Integrity'] = Result 'PASS' 'HVCI / Memory Integrity is running.'
}
elseif ($configured -contains 2) {
    $checks['Memory Integrity'] = Result 'WARN' 'Memory Integrity is configured but not running.'
}
elseif (-not $dg) {
    $checks['Memory Integrity'] = Result 'UNKNOWN' 'Device Guard status unavailable.'
}
else {
    $checks['Memory Integrity'] = Result 'WARN' 'Memory Integrity is not reported as running.'
}

$props = @()
if ($dg) {
    $props = @($dg.AvailableSecurityProperties | ForEach-Object { [int]$_ })
}

if ($props -contains 3) {
    $checks['IOMMU / DMA'] = Result 'INFO' 'Windows reports DMA protection capability. This does not prove FACEIT enforcement.'
}
else {
    $checks['IOMMU / DMA'] = Result 'UNKNOWN' 'Cannot confirm IOMMU. Verify VT-d / AMD-Vi in the exact motherboard manual.'
}

if (-not $os) {
    $checks['Windows'] = Result 'UNKNOWN' 'Windows version unavailable.'
}
elseif ($os.Caption -match 'Windows 11') {
    $checks['Windows'] = Result 'INFO' "$($os.Caption), build $($os.BuildNumber). Confirm current FACEIT policy; account-specific rollout is not visible locally."
}
elseif ($os.Caption -match 'Windows 10') {
    $checks['Windows'] = Result 'WARN' "$($os.Caption), build $($os.BuildNumber). Do not automatically classify Windows 10 as unsupported; confirm current FACEIT policy and ESU status."
}
else {
    $checks['Windows'] = Result 'UNKNOWN' "Unrecognized Windows edition: $($os.Caption)"
}

if ($board -and $board.Product) {
    $checks['Motherboard'] = Result 'INFO' "$($board.Manufacturer) $($board.Product). Verify exact model/revision before firmware guidance."
}
else {
    $checks['Motherboard'] = Result 'UNKNOWN' 'Motherboard model unavailable.'
}

if ($bios) {
    $checks['BIOS'] = Result 'INFO' "BIOS $($bios.SMBIOSBIOSVersion -join ', '), date $($bios.ReleaseDate). Age alone is not a reason to update."
}
else {
    $checks['BIOS'] = Result 'UNKNOWN' 'BIOS details unavailable.'
}

try {
    $vol = Get-BitLockerVolume -MountPoint $env:SystemDrive -ErrorAction Stop | Select-Object -First 1
    if ($vol) {
        $system.BitLocker = [string]$vol.ProtectionStatus
        $checks['BitLocker status'] = Result 'INFO' "Protection status: $($vol.ProtectionStatus). Make sure you personally have recovery-key access before firmware changes. No key was read or stored."
    }
    else {
        $checks['BitLocker status'] = Result 'UNKNOWN' 'No BitLocker volume record returned.'
    }
}
catch {
    $checks['BitLocker status'] = Result 'UNKNOWN' 'Could not query BitLocker status. Check manually before firmware changes.'
}

$output = [ordered]@{
    schema_version = 2
    generated = (Get-Date).ToString('yyyy-MM-ddTHH:mm:ssK')
    scanner = 'IVX FACEIT READY / read-only'
    system = $system
    checks = $checks
    limitations = @(
        'Local diagnostic aid only; not FACEIT approval or server-side attestation.'
        'Inspect TPM Attestation and Storage in tpm.msc.'
        'Windows DMA capability does not prove FACEIT IOMMU enforcement.'
        'Requirements can vary by FACEIT policy, rollout and account.'
        'No settings, firmware, drivers, services, registry values, boot configuration or recovery keys were changed or collected.'
    )
}

$json = ConvertTo-Json -InputObject $output -Depth 8 -Compress
Write-Output $json
