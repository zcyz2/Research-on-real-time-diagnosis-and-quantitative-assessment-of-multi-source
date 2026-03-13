Add-Type -AssemblyName System.Windows.Forms
$rtb = New-Object System.Windows.Forms.RichTextBox
$desktop = [Environment]::GetFolderPath('Desktop')
$file = Get-ChildItem $desktop | Where-Object {$_.Name -like '*功能需求*'}
if ($file) {
    $rtb.Rtf = Get-Content $file.FullName -Raw
    $rtb.Text | Out-File "requirements.txt" -Encoding UTF8
    Write-Host "文件已转换: $($file.FullName)"
} else {
    Write-Host "未找到文件"
}
