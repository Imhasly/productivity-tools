<#
Sets up the Productivity Tools suite on a Windows 11 PC.  Run it from anywhere:

    powershell -ExecutionPolicy Bypass -File ".\Productivity Tools\setup.ps1" -Install

It fetches the four other tools as folders beside this one (skipping any already there), puts
a "Productivity tools" icon on the desktop, and lists anything the tools need that is missing,
with the command that fixes it.  With -Install it runs those commands for you: Pillow,
ReportLab, ffmpeg, VoiceTo's own environment and speech models (a large download) and MarkIt's
CAD capture program.
#>
param(
    [string]$Owner = "Imhasly",  # the GitHub account the other tools are fetched from
    [string]$ShortcutFolder = [Environment]::GetFolderPath("Desktop"),
    [switch]$NoFetch,  # do not fetch the other tools
    [switch]$Install  # install what is missing, instead of only listing it
)
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$suite = Split-Path $here -Parent
$voiceto = Join-Path $suite "VoiceTo"
$markit = Join-Path $suite "MarkIt"
# The launcher looks for the other tools by these folder names, beside its own folder.
$tools = [ordered]@{ "ProjectTrack" = "projecttrack"; "RecordAll" = "recordall"
                     "VoiceTo" = "voiceto"; "MarkIt" = "markit" }

if ((Split-Path $here -Leaf) -ne "Productivity Tools") {
    # RecordAll imports the shared look from a folder of exactly this name beside its own.
    "This folder is called '$(Split-Path $here -Leaf)', but it must be called 'Productivity Tools', in a folder"
    "of its own for the suite: the other four tools are fetched beside it, and RecordAll finds the"
    "launcher by that name.  Nothing has been fetched or changed.  To put it right, clone it again"
    "into a suite folder under that name and run setup.ps1 from there:"
    ""
    "    git clone https://github.com/$Owner/productivity-tools.git `"<suite>\Productivity Tools`""
    "    powershell -ExecutionPolicy Bypass -File `"<suite>\Productivity Tools\setup.ps1`""
    exit 1
}

# Look with the PATH a new window would have, so that Git, Python or ffmpeg installed since
# this shell was opened is found.
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")

function Invoke-Checked([scriptblock]$run) {
    # "Continue", so that a line the program prints on stderr does not stop the script; its
    # exit code decides whether it worked.
    $ErrorActionPreference = "Continue"
    $global:LASTEXITCODE = -1  # stays so when the program cannot even be started
    & $run
    if ($LASTEXITCODE -ne 0) { throw "it ended with exit code $LASTEXITCODE" }
}

function Find-Python {
    # py is asked for the path as hex: printed as text, a user folder with an accent in its
    # name is garbled on the way, and nothing is found at the garbled path.
    $ErrorActionPreference = "Continue"  # with "Stop", any line py prints on stderr would stop the script
    if (-not (Get-Command py.exe -ErrorAction SilentlyContinue)) { return }
    $hex = & py.exe -3.12 -c "import sys; print(sys.executable.encode().hex())" 2>$null | Select-Object -Last 1
    if ($LASTEXITCODE -ne 0 -or -not $hex) { return }
    $found = [Text.Encoding]::UTF8.GetString([byte[]]($hex.Trim() -split "(..)" -ne "" | ForEach-Object { [Convert]::ToByte($_, 16) }))
    if (Test-Path -LiteralPath $found) { $found }
}

function Get-VoiceToGap([string]$python) {
    # What VoiceTo's environment still lacks, or nothing when it is complete: its package and
    # speech engine must import, and its speech models must be on disk.  An older VoiceTo has no
    # missing_models(); then the import alone decides.
    $ErrorActionPreference = "SilentlyContinue"  # its errors are summed up in the answer
    $global:LASTEXITCODE = -1  # stays so when python.exe cannot even be started
    $models = & $python -c "import voiceto, onnx_asr, voiceto.cli as c; f = getattr(c, 'missing_models', None); print(', '.join(f() if f else []))" 2>$null
    if ($LASTEXITCODE -ne 0) { return "its environment is there, but VoiceTo does not start in it yet" }
    if ("$models".Trim()) { return "these speech models are still to download: $("$models".Trim())" }
    return $null
}

function Find-Missing {
    # What the tools still need: each with what to tell the user, the command to show, and how to do it.
    $python = Find-Python
    if (-not $python) {
        @{ What = "Python 3.12 is not installed."
           Show = "winget install --id Python.Python.3.12 -e --source winget --accept-source-agreements --accept-package-agreements"
           Do = { winget install --id Python.Python.3.12 -e --source winget --accept-source-agreements --accept-package-agreements } }
    }
    else {
        & { $ErrorActionPreference = "Continue"; & $python -c "import PIL" 2>$null }  # so a traceback does not stop the script
        if ($LASTEXITCODE -ne 0) {
            @{ What = "Pillow is not installed (the launcher, ProjectTrack and MarkIt draw with it)."
               Show = "py -3.12 -m pip install Pillow"; Do = { & py.exe -3.12 -m pip install Pillow } }
        }
        & { $ErrorActionPreference = "Continue"; & $python -c "import reportlab" 2>$null }
        if ($LASTEXITCODE -ne 0) {
            @{ What = "ReportLab is not installed (RecordAll's summary.py lays meeting summaries out as PDFs with it)."
               Show = "py -3.12 -m pip install reportlab"; Do = { & py.exe -3.12 -m pip install reportlab } }
        }
    }
    if (-not (Get-Command ffmpeg.exe -ErrorAction SilentlyContinue)) {
        @{ What = "ffmpeg is not on the PATH (RecordAll packs and reads recordings with it)."
           Show = "winget install --id Gyan.FFmpeg -e --source winget --accept-source-agreements --accept-package-agreements"
           Do = { winget install --id Gyan.FFmpeg -e --source winget --accept-source-agreements --accept-package-agreements } }
    }
    if (Test-Path -LiteralPath $voiceto) {
        $install = @{ Show = "powershell -ExecutionPolicy Bypass -File `"$voiceto\install.ps1`""
                      Do = { powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $voiceto "install.ps1") } }
        $venv = Join-Path $voiceto ".venv\Scripts\python.exe"
        if (-not (Test-Path -LiteralPath $venv)) {
            $install.What = "VoiceTo is not installed yet (RecordAll runs on its environment too).  This downloads its speech models, which are large."
            $install
        }
        else {
            $gap = Get-VoiceToGap $venv
            if ($gap) {
                $install.What = "VoiceTo is only half installed: $gap.  Run its installer again to finish it; it carries on from what is already downloaded."
                $install
            }
        }
    }
    if (Test-Path -LiteralPath $markit) {
        $build = @{ Show = "powershell -ExecutionPolicy Bypass -File `"$markit\Build.ps1`" -OutputPath `"$markit\Draftmark.exe`""
                    Do = { powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $markit "Build.ps1") -OutputPath (Join-Path $markit "Draftmark.exe") } }
        $program = Get-Item -LiteralPath (Join-Path $markit "Draftmark.exe") -ErrorAction SilentlyContinue
        if (-not $program) {
            $build.What = "MarkIt's CAD capture program is not built (needed for STL and Onshape views and for 'Get an agent to add images'; snips, pasted images and image files work without it)."
            $build
        }
        elseif (Get-ChildItem -LiteralPath (Join-Path $markit "src") -Filter *.cs -ErrorAction SilentlyContinue |
                Where-Object { $_.LastWriteTimeUtc -gt $program.LastWriteTimeUtc }) {
            # As after a "git pull" that changed its source.  The editor and this program each work out
            # where MarkIts are saved, so they must come from the same version of MarkIt.
            $build.What = "MarkIt's CAD capture program is older than its source, as after an update.  Close MarkIt and build it again, so that it and the editor save in the same place."
            $build
        }
    }
}

$absent = @()
foreach ($folder in $tools.Keys) {
    $path = Join-Path $suite $folder
    if (Test-Path -LiteralPath $path) { "have     $folder" }
    elseif ($NoFetch) { $absent += "$folder is not beside this folder.  Run this script without -NoFetch." }
    else {
        "fetching $folder"
        try { Invoke-Checked { git clone --quiet "https://github.com/$Owner/$($tools[$folder]).git" $path } }
        catch { $absent += "$folder could not be fetched from https://github.com/$Owner/$($tools[$folder])." }
    }
}

$missing = @(Find-Missing)
if ($Install -and $missing) {
    foreach ($item in $missing) {
        ""
        "installing: $($item.Show)"
        try { Invoke-Checked $item.Do } catch { "  that did not work: $_" }
    }
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
    $missing = @(Find-Missing)  # look again, with the PATH as a new window would have it
}

$python = Find-Python
if ($python) {
    $link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $ShortcutFolder "Productivity tools.lnk"))
    $link.TargetPath = Join-Path (Split-Path $python -Parent) "pythonw.exe"  # no console window
    $link.Arguments = '"' + (Join-Path $here "tools.py") + '"'
    $link.WorkingDirectory = $here
    $link.IconLocation = (Join-Path $here "tools.ico") + ",0"
    $link.Save()
    "icon     Productivity tools, in $ShortcutFolder"
}

""
if ($absent -or $missing) {
    "Still to do:"
    $absent | ForEach-Object { "  - $_" }
    $missing | ForEach-Object { "  - $($_.What)"; "      $($_.Show)" }
    if ($missing -and -not $Install) { "Or run this script again with -Install and it does these for you." }
}
else { "Everything is in place.  Open Productivity tools from the desktop." }
