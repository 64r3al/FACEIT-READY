# IVX FACEIT READY — READ ONLY. No firmware, registry, boot or security settings are changed.
$ErrorActionPreference="SilentlyContinue"
function R($s,$d){@{status=$s;detail=[string]$d}}
$checks=[ordered]@{};$system=[ordered]@{}
$os=Get-CimInstance Win32_OperatingSystem
$cpu=Get-CimInstance Win32_Processor|Select-Object -First 1
$board=Get-CimInstance Win32_BaseBoard|Select-Object -First 1
$bios=Get-CimInstance Win32_BIOS|Select-Object -First 1
$system.Computer=$env:COMPUTERNAME
$system.Windows="$($os.Caption) $($os.Version) (Build $($os.BuildNumber))"
$system.CPU=$cpu.Name
$system.Motherboard="$($board.Manufacturer) $($board.Product)"
$system.BIOSVersion=$bios.SMBIOSBIOSVersion -join ", "
$system.BIOSDate=[string]$bios.ReleaseDate

$fw=(Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control" -Name PEFirmwareType).PEFirmwareType
$uefi=($fw -eq 2)
$checks.UEFI=if($uefi){R "PASS" "Windows booted in UEFI mode."}elseif($fw -eq 1){R "FAIL" "Legacy BIOS boot detected; Secure Boot requires UEFI. Do not convert without checking disk/boot configuration."}else{R "UNKNOWN" "Could not determine firmware boot mode."}

try{$sb=Confirm-SecureBootUEFI;if($sb){$checks["Secure Boot"]=R "PASS" "Secure Boot is enabled."}else{$checks["Secure Boot"]=R "FAIL" "Secure Boot is supported but disabled."}}catch{if(!$uefi){$checks["Secure Boot"]=R "FAIL" "Legacy boot mode; Secure Boot cannot be enabled in the current boot mode."}else{$checks["Secure Boot"]=R "UNKNOWN" "Firmware did not expose Secure Boot state."}}

$tpm=Get-Tpm;$tw=Get-CimInstance -Namespace root\CIMV2\Security\MicrosoftTpm -ClassName Win32_Tpm
$spec=if($tw){[string]$tw.SpecVersion}else{[string]$tpm.TpmVersion}
if($tpm.TpmPresent -and $tpm.TpmReady -and $spec -match "2\.0"){$checks["TPM 2.0"]=R "PASS" "TPM present, ready; specification $spec."}
elseif($tpm -and !$tpm.TpmPresent){$checks["TPM 2.0"]=R "FAIL" "No TPM detected. Intel PTT / AMD fTPM may be disabled or unsupported."}
elseif($tpm.TpmPresent -and $spec -notmatch "2\.0"){$checks["TPM 2.0"]=R "FAIL" "TPM detected but specification is '$spec', not 2.0."}
elseif($tpm.TpmPresent){$checks["TPM 2.0"]=R "WARN" "TPM present but not ready."}else{$checks["TPM 2.0"]=R "UNKNOWN" "Could not read TPM state."}

if($cpu.VirtualizationFirmwareEnabled -eq $true){$checks.Virtualization=R "PASS" "CPU virtualization is enabled in firmware."}elseif($cpu.VirtualizationFirmwareEnabled -eq $false){$checks.Virtualization=R "FAIL" "CPU virtualization is disabled in firmware."}else{$checks.Virtualization=R "UNKNOWN" "Could not confirm firmware virtualization."}

$dg=Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard
if($dg){
 $v=[int]$dg.VirtualizationBasedSecurityStatus
 $checks.VBS=if($v -eq 2){R "PASS" "VBS is running."}elseif($v -eq 1){R "WARN" "VBS configured but not running."}else{R "WARN" "VBS not reported as running."}
 $run=@($dg.SecurityServicesRunning|%{[int]$_})
 $checks["Memory Integrity"]=if($run -contains 2){R "PASS" "HVCI / Memory Integrity is running."}else{R "WARN" "HVCI is not reported as running."}
 $props=@($dg.AvailableSecurityProperties|%{[int]$_})
 $checks["IOMMU / DMA"]=if($props -contains 3){R "INFO" "Windows reports DMA protection as available; this does not prove FACEIT enforcement state."}else{R "UNKNOWN" "No definitive IOMMU state exposed. Check VT-d / AMD-Vi and Kernel DMA Protection."}
}else{$checks.VBS=R "UNKNOWN" "DeviceGuard data unavailable.";$checks["Memory Integrity"]=R "UNKNOWN" "DeviceGuard data unavailable.";$checks["IOMMU / DMA"]=R "UNKNOWN" "Cannot confirm DMA protection."}

$cap=[string]$os.Caption
$checks.Windows=if($cap -match "Windows 11"){R "PASS" "$cap, build $($os.BuildNumber)."}elseif($cap -match "Windows 10"){R "WARN" "Windows 10 detected. Confirm current FACEIT support and rollout policy."}else{R "FAIL" "Unsupported or unrecognized Windows edition: $cap"}
$checks.Motherboard=if($board.Product){R "INFO" "$($board.Manufacturer) $($board.Product)."}else{R "UNKNOWN" "Motherboard model unavailable."}
$checks.BIOS=if($bios){R "INFO" "BIOS $($bios.SMBIOSBIOSVersion -join ', '), date $($bios.ReleaseDate). Age alone does not mean an update is required."}else{R "UNKNOWN" "BIOS details unavailable."}
$out=[ordered]@{generated=(Get-Date).ToString("yyyy-MM-dd HH:mm:ss zzz");system=$system;checks=$checks;bios_guidance="No automatic BIOS update decision. Compare exact motherboard model and BIOS release notes; update only for a relevant vendor/FACEIT compatibility fix."}
$out|ConvertTo-Json -Depth 6 -Compress
