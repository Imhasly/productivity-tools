<#
Installs the Productivity Tools suite on a Windows 11 PC from nothing.  Paste this one line
into PowerShell:

    irm https://raw.githubusercontent.com/Imhasly/productivity-tools/main/install.ps1 | iex

It installs Git and Python 3.12 if they are missing (with winget; Windows may ask you to
approve each), makes the suite folder, fetches the launcher into it and runs its setup.ps1
with -Install.  That fetches the other four tools, installs what they need and puts a
"Productivity tools" icon on the desktop.  VoiceTo's speech models are the big part: about
4.3 GB from Hugging Face.

The suite goes in "Productivity Tools Suite" in your user folder.  To choose another place,
set it first:    $env:PRODUCTIVITY_TOOLS = "D:\Tools"
Run it again at any time: it skips what is already there.
#>
& {  # everything inside the braces, so the pasted line leaves the PowerShell window's settings as they were
[CmdletBinding()]  # a misspelt parameter stops it, instead of installing into the default folder
param(
    [string]$Folder = $(if ($env:PRODUCTIVITY_TOOLS) { $env:PRODUCTIVITY_TOOLS } else { Join-Path $env:USERPROFILE "Productivity Tools Suite" }),
    [string]$Owner = "Imhasly",  # the GitHub account the tools are fetched from
    [string]$ShortcutFolder = ""  # where the icon goes; the desktop when empty
)
$ErrorActionPreference = "Stop"

function Update-Path {  # what a new PowerShell window would have, so a fresh install is found at once
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}

function Install-WithWinget([string]$id, [string]$what) {
    if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) {
        throw "$what is missing and winget is not available to install it.  Install $what yourself, then run this again."
    }
    "installing $what"
    $ErrorActionPreference = "Continue"  # a line winget prints on stderr must not stop the script
    winget install --id $id -e --source winget --accept-source-agreements --accept-package-agreements
    Update-Path
}

$notFound = "is still not found.  If Windows asked you to approve its install and it was turned down, run this again and approve it.  Otherwise close this window, open a new PowerShell and run this again."
if (-not (Get-Command git.exe -ErrorAction SilentlyContinue)) { Install-WithWinget "Git.Git" "Git" }
if (-not (Get-Command git.exe -ErrorAction SilentlyContinue)) { throw "Git $notFound" }

$hasPython = $false
if (Get-Command py.exe -ErrorAction SilentlyContinue) {
    # "Continue" only inside the braces, so py's "No suitable Python runtime found" does not stop the script
    & { $ErrorActionPreference = "Continue"; & py.exe -3.12 -c "pass" 2>$null }; $hasPython = $LASTEXITCODE -eq 0
}
if (-not $hasPython) {
    Install-WithWinget "Python.Python.3.12" "Python 3.12"
    if (-not (Get-Command py.exe -ErrorAction SilentlyContinue)) { throw "Python 3.12 $notFound" }
}

New-Item -ItemType Directory -Force -Path $Folder | Out-Null
$launcher = Join-Path $Folder "Productivity Tools"
if (Test-Path -LiteralPath $launcher) { "have     Productivity Tools" }
else {
    "fetching Productivity Tools"
    & { $ErrorActionPreference = "Continue"; git clone --quiet "https://github.com/$Owner/productivity-tools.git" $launcher }
    if ($LASTEXITCODE -ne 0) { throw "The launcher could not be fetched from https://github.com/$Owner/productivity-tools." }
}

$setup = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", (Join-Path $launcher "setup.ps1"), "-Install", "-Owner", $Owner)
if ($ShortcutFolder) { $setup += "-ShortcutFolder", $ShortcutFolder }
& { $ErrorActionPreference = "Continue"; & powershell.exe @setup }  # setup.ps1 says itself what is still to do
""
"The suite is in $Folder"
} @args
