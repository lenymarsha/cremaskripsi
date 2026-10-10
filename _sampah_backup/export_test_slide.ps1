$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open('c:\SKRIPSI\crema\test_out.pptx', [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
$slide = $pres.Slides.Item(5)
$out = 'c:\SKRIPSI\crema\template_slides_png\test_slide_5.png'
$slide.Export($out, 'PNG', 1920, 1080)
$pres.Close()
$ppt.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
Write-Host 'Exported slide 5 successfully'
