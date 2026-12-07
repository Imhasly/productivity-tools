<#
Sets up the Productivity Tools suite on a Windows 11 PC.  Run it from anywhere:

    powershell -ExecutionPolicy Bypass -File ".\Productivity Tools\setup.ps1" -Install

It fetches the four other tools as folders beside this one (skipping any already there), puts
a "Productivity tools" icon on the desktop, and lists anything the tools need that is missing,
with the command that fixes it.  With -Install it runs those commands for you: Pillow, ffmpeg,
VoiceTo's own environment and speech models (a large download) and MarkIt's CAD capture program.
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
# The launcher looks for the other tools by these folder names, beside its own folder.
$tools = [ordered]@{ "ProjectTrack" = "projecttrack"; "RecordAll" = "recordall"
                     "VoiceTo" = "voiceto"; "MarkIt" = "markit" }

function Find-Python {
    $ErrorActionPreference = "Continue"  # with "Stop", any line py prints on stderr would stop the script
    if (Get-Command py.exe -ErrorAction SilentlyContinue) { & py.exe -3.12 -c "import sys; print(sys.executable)" 2>$null }
}

function Find-Missing {
    # What the tools still need: each with what to tell the user, the command to show, and how to do it.
    $python = Find-Python
    if (-not $python) {
        @{ What = "Python 3.12 is not installed."; Show = "winget install --id Python.Python.3.12 -e"
           Do = { winget install --id Python.Python.3.12 -e } }
    }
    else {
        & { $ErrorActionPreference = "Continue"; & $python -c "import PIL" 2>$null }  # so a traceback does not stop the script
        if ($LASTEXITCODE -ne 0) {
            @{ What = "Pillow is not installed (the launcher, ProjectTrack and MarkIt draw with it)."
               Show = "py -3.12 -m pip install Pillow"; Do = { & py.exe -3.12 -m pip install Pillow } }
        }
    }
    if (-not (Get-Command ffmpeg.exe -ErrorAction SilentlyContinue)) {
        @{ What = "ffmpeg is not on the PATH (RecordAll packs and reads recordings with it)."
           Show = "winget install --id Gyan.FFmpeg -e"; Do = { winget install --id Gyan.FFmpeg -e } }
    }
    $voiceto = Join-Path $suite "VoiceTo"
    if ((Test-Path -LiteralPath $voiceto) -and -not (Test-Path -LiteralPath (Join-Path $voiceto ".venv\Scripts\pythonw.exe"))) {
        @{ What = "VoiceTo is not installed yet (RecordAll runs on its environment too).  This downloads its speech models, which are large."
           Show = "powershell -ExecutionPolicy Bypass -File `"$voiceto\install.ps1`""
           Do = { powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $voiceto "install.ps1") }.GetNewClosure() }
    }
    $markit = Join-Path $suite "MarkIt"
    if ((Test-Path -LiteralPath $markit) -and -not (Test-Path -LiteralPath (Join-Path $markit "Draftmark.exe"))) {
        @{ What = "MarkIt's CAD capture program is not built (needed for STL and Onshape views and for 'Get an agent to add images'; snips, pasted images and image files work without it)."
           Show = "powershell -ExecutionPolicy Bypass -File `"$markit\Build.ps1`" -OutputPath `"$markit\Draftmark.exe`""
           Do = { powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $markit "Build.ps1") -OutputPath (Join-Path $markit "Draftmark.exe") }.GetNewClosure() }
    }
}

$absent = @()
foreach ($folder in $tools.Keys) {
    $path = Join-Path $suite $folder
    if (Test-Path -LiteralPath $path) { "have     $folder" }
    elseif ($NoFetch) { $absent += "$folder is not beside this folder.  Run this script without -NoFetch." }
    else {
        "fetching $folder"
        git clone --quiet "https://github.com/$Owner/$($tools[$folder]).git" $path
        if ($LASTEXITCODE -ne 0) { $absent += "$folder could not be fetched from https://github.com/$Owner/$($tools[$folder])." }
    }
}

$missing = @(Find-Missing)
if ($Install -and $missing) {
    foreach ($item in $missing) {
        ""
        "installing: $($item.Show)"
        try { & $item.Do } catch { "  that did not work: $_" }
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
