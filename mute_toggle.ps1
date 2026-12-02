param([string]$Action = "mute")

Add-Type @"
using System;
using System.Runtime.InteropServices;
public class VolKey {
  [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
}
"@
# VK_VOLUME_MUTE = 0xAD, KEYEVENTF_KEYUP = 0x02
# 记录状态文件，避免多次 toggle 反了
$stateFile = "E:\xmanbian\games_local\.mute_state"
$muted = Test-Path $stateFile

if ($Action -eq "mute" -and -not $muted) {
  [VolKey]::keybd_event(0xAD, 0, 0, [UIntPtr]::Zero)
  [VolKey]::keybd_event(0xAD, 0, 0x02, [UIntPtr]::Zero)
  "muted" | Set-Content -LiteralPath $stateFile -Encoding ascii
  "muted (toggled off)"
} elseif ($Action -eq "unmute" -and $muted) {
  [VolKey]::keybd_event(0xAD, 0, 0, [UIntPtr]::Zero)
  [VolKey]::keybd_event(0xAD, 0, 0x02, [UIntPtr]::Zero)
  Remove-Item -LiteralPath $stateFile -Force
  "unmuted (toggled back on)"
} else {
  "no-op (action=$Action muted=$muted)"
}
