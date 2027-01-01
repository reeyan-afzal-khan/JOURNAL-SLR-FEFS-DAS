<#
.SYNOPSIS
    Builds DAS-SLR-Paper.pdf from the workbook and the Typst files.
.DESCRIPTION
    .\build.ps1              compiles the paper, after reading the workbook if it has changed
    .\build.ps1 -Submission  also writes submission\, the files that Geodata and AI asks for:
                             anonymized manuscript (LaTeX), title page, highlights, figures
                             and supplementary files
    .\build.ps1 -All         does both, updates the CSV files, redraws the figures, runs the
                             notebook and checks that everything agrees

    Typst does not have to be installed separately. The script uses the compiler
    inside the VS Code extension "Tinymist Typst", or `typst` if it is on the PATH.
#>
[CmdletBinding()]
param([switch]$All, [switch]$Submission)

$ErrorActionPreference = 'Stop'
$pdf = Join-Path $PSScriptRoot 'DAS-SLR-Paper.pdf'

function Find-Typst {
    $cli = Get-Command typst -ErrorAction SilentlyContinue
    if ($cli) { return $cli.Source }
    $found = foreach ($editor in '.vscode', '.vscode-insiders', '.cursor', '.windsurf', '.vscode-oss') {
        Get-ChildItem (Join-Path $HOME "$editor\extensions\myriad-dreamin.tinymist-*\out\tinymist.exe") -ErrorAction SilentlyContinue
    }
    if (-not $found) { throw 'No Typst compiler found. Install the VS Code extension "Tinymist Typst" and run this again.' }
    ($found | Sort-Object { [version][regex]::Match($_.FullName, 'tinymist-(\d+\.\d+\.\d+)').Groups[1].Value } | Select-Object -Last 1).FullName
}

function Start-Step([string]$Name, [string]$Arguments) {
    $log = New-TemporaryFile
    $step = Start-Process $python "-X utf8 $Arguments" -NoNewWindow -PassThru -RedirectStandardError $log
    $null = $step.Handle                             # keeps the exit code readable
    [pscustomobject]@{ Name = $Name; Process = $step; Log = $log }
}

function Wait-Step($Steps) {
    $Steps.Process | Wait-Process
    $failed = $Steps | Where-Object { $_.Process.ExitCode }
    $failed | ForEach-Object { Get-Content $_.Log -Tail 15 | Write-Host }
    $Steps.Log | Remove-Item
    if ($failed) { throw "Failed: $($failed.Name -join ', '). The message is above." }
}

function Invoke-Typst([string[]]$Options = @()) {
    $log = New-TemporaryFile
    $arguments = @('compile', '--root', "`"$PSScriptRoot`"", '--font-path', 'paper/fonts') + $Options + @('paper/main.typ', "`"$pdf`"")
    $run = Start-Process $typst $arguments -NoNewWindow -Wait -PassThru -RedirectStandardError $log
    $message = [IO.File]::ReadAllText($log).Trim()
    Remove-Item $log
    [pscustomobject]@{ ExitCode = $run.ExitCode; Message = $message }
}

Push-Location $PSScriptRoot
try {
    $python = (Get-Command python -ErrorAction SilentlyContinue).Source
    if (-not $python) { throw 'Python was not found on the PATH.' }
    & $python -c "import importlib.util as u, sys; sys.exit(not all(map(u.find_spec, ('pandas', 'openpyxl', 'matplotlib', 'plotly'))))"
    if ($LASTEXITCODE) { throw 'Python packages are missing. Run: python -m pip install -r requirements.txt' }
    $typst = Find-Typst

    if (Test-Path $pdf) {
        try { [IO.File]::Open($pdf, 'Open', 'ReadWrite', 'None').Close() }
        catch { throw 'DAS-SLR-Paper.pdf is open in another program. Close it and run this again.' }
    }

    # These steps only read the workbook and write different files, so they run at the same time.
    $steps = @()
    $facts = Get-Item paper/data/facts.json -ErrorAction SilentlyContinue
    $sources = Get-Item DAS-SLR-Workbook.xlsx, scripts/review.py
    if ($All -or -not $facts -or ($sources.LastWriteTime | Measure-Object -Maximum).Maximum -gt $facts.LastWriteTime) {
        $steps += Start-Step 'numbers for the paper' 'scripts/review.py'
    }
    if ($All) {
        $steps += Start-Step 'CSV files' 'scripts/export_csv.py'
        $steps += Start-Step 'figures' 'scripts/make_figures.py'
        $steps += Start-Step 'notebook' '-W ignore -m jupyter nbconvert --to notebook --execute --inplace notebooks/DAS-SLR-Charts.ipynb'
    }
    if ($steps) { Wait-Step $steps }

    $journal = if ($All -or $Submission) { Start-Step 'files for the journal' 'scripts/export_submission.py' }
    $run = Invoke-Typst
    if ($run.ExitCode -and $run.Message -match 'internal error') {
        # A bug in the PDF tags of Typst 0.15 can stop the export at an unlucky page break.
        Write-Host 'Typst reported an internal error. Trying again without accessibility tags.'
        $run = Invoke-Typst '--no-pdf-tags'
    }
    if ($run.Message) { Write-Host $run.Message }
    if ($run.ExitCode) { throw 'The paper did not compile. The message is above.' }
    Write-Host "Wrote DAS-SLR-Paper.pdf ($([math]::Round((Get-Item $pdf).Length / 1MB, 1)) MB)"
    if ($journal) { Wait-Step $journal }

    if ($All) {
        & $python -X utf8 scripts/verify.py
        if ($LASTEXITCODE) { throw 'The parts of the project do not agree. See the lines marked FAIL.' }
    }
}
finally { Pop-Location }
