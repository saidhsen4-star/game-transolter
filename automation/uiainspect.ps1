Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes,System.Windows.Forms
$p = Get-Process | Where-Object { $_.MainWindowTitle -like "*فانتۆم*" } | Select-Object -First 1
if(-not $p){ Write-Output "installer not found"; exit }
Write-Output "pid $($p.Id) title $($p.MainWindowTitle)"
$root = [System.Windows.Automation.AutomationElement]::RootElement
$cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, $p.Id)
$win = $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $cond)
if(-not $win){ Write-Output "window not found"; exit }
$r = $win.Current.BoundingRectangle
Write-Output ("rect {0},{1} {2}x{3}" -f $r.X,$r.Y,$r.Width,$r.Height)
$bcond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Button)
$btns = $win.FindAll([System.Windows.Automation.TreeScope]::Descendants, $bcond)
foreach($b in $btns){ Write-Output ("BTN '{0}' at {1},{2}" -f $b.Current.Name, $b.Current.BoundingRectangle.X, $b.Current.BoundingRectangle.Y) }
$scr = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
Write-Output ("screen {0}x{1}" -f $scr.Width,$scr.Height)
