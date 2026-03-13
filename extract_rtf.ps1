Add-Type -AssemblyName System.Windows.Forms
$rtb = New-Object System.Windows.Forms.RichTextBox
$rtb.Rtf = Get-Content 'c:\Users\赵聪遇\Desktop\功能需求说明书.rtf' -Raw
$rtb.Text
