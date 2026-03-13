Add-Type -AssemblyName System.Windows.Forms
$rtb = New-Object System.Windows.Forms.RichTextBox
$currentPath = "d:\Graduated_student\Research on real-time diagnosis and quantitative assessment of multi-source\Research on real-time diagnosis and quantitative assessment of multi-source\功能需求说明书.rtf"
$rtb.Rtf = Get-Content $currentPath -Raw -Encoding Default
$text = $rtb.Text
$text | Out-File 'requirements_extracted.txt' -Encoding UTF8
Write-Host "Done"
