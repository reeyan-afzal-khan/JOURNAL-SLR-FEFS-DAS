# Recalculate a workbook in a hidden copy of Excel and save the results.
# Usage: powershell -File scripts/recalc.ps1 DAS-SLR-Workbook.xlsx
param([Parameter(Mandatory)][string]$Path)

$ErrorActionPreference = 'Stop'
$full = (Resolve-Path $Path).Path
$excel = New-Object -ComObject Excel.Application
try {
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $book = $excel.Workbooks.Open($full, 0, $false)
    if ($book.ReadOnly) { throw "$full is open in another program. Close it and run this again." }
    $excel.CalculateFull()
    $book.Save()
    $book.Close($false)
    Write-Output "Recalculated $(Split-Path $full -Leaf)"
}
finally {
    $excel.Quit()
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
    [GC]::Collect()
}
