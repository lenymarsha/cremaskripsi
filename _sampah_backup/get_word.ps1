
$w = [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
Write-Host 'Active Doc Name:' $w.ActiveDocument.Name
Write-Host 'Active Doc FullName:' $w.ActiveDocument.FullName
Write-Host 'Is Saved:' $w.ActiveDocument.Saved
$t = $w.ActiveDocument.Range().Text
[System.IO.File]::WriteAllText('c:\SKRIPSI\crema\word_active.txt', $t, [System.Text.Encoding]::UTF8)
Write-Host 'Saved word_active.txt successfully!'
