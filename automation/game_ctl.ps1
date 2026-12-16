param([string]$Shot = "shot", [string[]]$Keys = @(), [int]$ClickX = -1, [int]$ClickY = -1, [int]$PreWait = 0)

$ErrorActionPreference = "Stop"
$T = "C:\Users\parja\AppData\Local\Temp\opencode"

Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WV {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern void keybd_event(byte b, byte scan, uint flags, UIntPtr extra);
  [DllImport("user32.dll")] public static extern void mouse_event(uint flags, int dx, int dy, uint data, UIntPtr extra);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  public struct RECT { public int Left, Top, Right, Bottom; }
}
"@

function GetGameWindow {
    $p = Get-Process PBZ -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
    if ($p) { return $p.MainWindowHandle }
    return [IntPtr]::Zero
}

function FocusGame {
    $h = GetGameWindow
    if ($h -eq [IntPtr]::Zero) { Write-Host "no game window"; return $false }
    if ([WV]::IsIconic($h)) { [WV]::ShowWindow($h, 9) | Out-Null; Start-Sleep -Milliseconds 400 }
    $r = New-Object WV+RECT
    [WV]::GetWindowRect($h, [ref]$r) | Out-Null
    $cx = [int](($r.Left + $r.Right) / 2)
    $ty = $r.Top + 12
    [WV]::SetCursorPos($cx, $ty) | Out-Null
    Start-Sleep -Milliseconds 120
    [WV]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 60
    [WV]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 450
    [WV]::SetForegroundWindow($h) | Out-Null
    Start-Sleep -Milliseconds 300
    $fg = [WV]::GetForegroundWindow()
    $p2 = 0
    [WV]::GetWindowThreadProcessId($fg, [ref]$p2) | Out-Null
    Write-Host "game=$h fg=$fg fgpid=$p2 rect=$($r.Left),$($r.Top),$($r.Right),$($r.Bottom)"
    return ($fg -eq $h)
}

function Shot([string]$name) {
    $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $path = Join-Path $T "$name.png"
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Output "shot: $path"
}

function Key([byte]$vk) {
    [WV]::keybd_event($vk, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 90
    [WV]::keybd_event($vk, 0, 2, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 420
}

function ClickAt([int]$x, [int]$y) {
    [WV]::SetCursorPos($x, $y) | Out-Null
    Start-Sleep -Milliseconds 150
    [WV]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 70
    [WV]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 900
}

$map = @{ "down" = 0x28; "up" = 0x26; "enter" = 0x0D; "esc" = 0x1B; "space" = 0x20; "tab" = 0x09; "left" = 0x25; "right" = 0x27; "o" = 0x4F; "p" = 0x50; "q" = 0x51; "e" = 0x45; "d" = 0x44; "a" = 0x41; "r" = 0x52; "f" = 0x46; "z" = 0x5A; "c" = 0x43 }

if ($PreWait -gt 0) { Start-Sleep -Seconds $PreWait }
$ok = FocusGame
Write-Host "focused: $ok"
if ($ok) {
    foreach ($k in $Keys) { if ($map.ContainsKey($k)) { Key $map[$k]; Write-Host "key $k" } }
    if ($ClickX -ge 0 -and $ClickY -ge 0) { ClickAt $ClickX $ClickY; Write-Host "click $ClickX,$ClickY" }
    Start-Sleep -Milliseconds 800
}
Shot $Shot
