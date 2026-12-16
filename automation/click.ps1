param([int]$x,[int]$y)
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class M {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint dx,uint dy,uint d,UIntPtr e);
  [DllImport("user32.dll")] public static extern IntPtr FindWindow(string c,string n);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int n);
}
"@
$p = Get-Process | Where-Object { $_.MainWindowTitle -like "*فانتۆم*" } | Select-Object -First 1
if($p){ [M]::ShowWindow($p.MainWindowHandle,9) | Out-Null; [M]::SetForegroundWindow($p.MainWindowHandle) | Out-Null }
Start-Sleep -Milliseconds 400
[M]::SetCursorPos($x,$y) | Out-Null
Start-Sleep -Milliseconds 150
[M]::mouse_event(0x0002,0,0,0,[UIntPtr]::Zero)
Start-Sleep -Milliseconds 60
[M]::mouse_event(0x0004,0,0,0,[UIntPtr]::Zero)
Write-Output "clicked $x,$y"
