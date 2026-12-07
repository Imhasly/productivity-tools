# Setting up Productivity Tools: instructions for an AI agent

You are helping someone install this suite on their own Windows 11 PC. Work through the
sections in order, in PowerShell. Each step says what you should see. If a step fails twice,
stop and tell the person what happened; do not improvise around it.

## What you are installing

Five tools, each its own repository, as five folders side by side in one suite folder:

| Folder (the name matters) | Repository | What it is |
|---|---|---|
| `Productivity Tools` | `productivity-tools` (this one) | The launcher window, `setup.ps1` and `install.ps1` |
| `ProjectTrack` | `projecttrack` | Count-up clocks for hours worked, one per project |
| `RecordAll` | `recordall` | Records a call; offline transcript on request |
| `VoiceTo` | `voiceto` | Offline push-to-talk dictation |
| `MarkIt` | `markit` | Marks up CAD snips as numbered change requests |

The launcher finds the others by those folder names, beside its own folder. Do not rename
the folders, nest them, or put them in different places.

## 1. Ask the person first

Get a clear yes to each of these before you run anything:

1. **Where the suite goes.** The default is `Productivity Tools Suite` in their user folder.
   It must be a folder they can write to without administrator rights (not `Program Files`).
2. **What will be installed.** Say it plainly:
   - Git and Python 3.12, if missing (installed with winget; Windows may show a prompt that
     only they can approve).
   - Pillow and ffmpeg.
   - VoiceTo's own Python environment (about 250 MB of packages) and its speech models
     (about 4.3 GB, downloaded once from Hugging Face). This is the long part.
   - A **Productivity tools** icon on their desktop.
3. **If they do not want the 4.3 GB download:** VoiceTo will not work, and neither will the
   RecordAll, which runs on VoiceTo's environment. ProjectTrack, MarkIt and the
   launcher still work. In that case use the steps in section 2b and leave out `-Install`.

## 2a. Install with one command

    irm https://raw.githubusercontent.com/Imhasly/productivity-tools/main/install.ps1 | iex

To use a different suite folder, set it first: `$env:PRODUCTIVITY_TOOLS = "D:\Tools"`.

You should see `fetching` lines for the five tools, pip and model-download output for
VoiceTo, and finally:

    Everything is in place.  Open Productivity tools from the desktop.

If it ends with `Still to do:` instead, go to section 4.

## 2b. Or install step by step

1. Check what is there:

       git --version
       py -3.12 --version

   Install whichever is missing, then open a new PowerShell window so it is found:

       winget install --id Git.Git -e
       winget install --id Python.Python.3.12 -e

2. Make the suite folder and fetch the launcher into it (replace `<suite>`):

       New-Item -ItemType Directory -Force "<suite>"
       git clone https://github.com/Imhasly/productivity-tools.git "<suite>\Productivity Tools"

3. Run the setup script. It fetches the other four tools, installs what is missing and makes
   the desktop icon:

       powershell -ExecutionPolicy Bypass -File "<suite>\Productivity Tools\setup.ps1" -Install

   Without `-Install` it fetches the tools and makes the icon, and only lists what is missing,
   with the command for each. Run the ones the person agreed to.

## 3. Check that it worked

1. All five folders exist in the suite folder, and `VoiceTo\.venv\Scripts\pythonw.exe` exists.
2. Run the tests. From each of `Productivity Tools`, `ProjectTrack` and `RecordAll`:

       & "..\VoiceTo\.venv\Scripts\python.exe" -m pytest tests -q

   and from `VoiceTo`:

       & ".venv\Scripts\python.exe" -m pytest -q

   Everything should pass. RecordAll reports one skipped test, which is expected:
   its summary tests need ReportLab, which VoiceTo's environment does not have.
3. Ask the person to double-click **Productivity tools** on the desktop. A dark card with
   four rows appears: MarkIt, VoiceTo, RecordAll, ProjectTrack. Clicking a row opens
   that tool.
4. Tell them how VoiceTo starts: click its row. The first time, its Settings window opens.
   After that it sits in the system tray; holding **Caps Lock** dictates into whatever app
   has the keyboard.

## 4. If something is still to do

`setup.ps1` ends with a `Still to do:` list, each item with the command that fixes it.
Run the command, then run `setup.ps1` again. The usual causes:

- **ffmpeg was only just installed.** Open a new PowerShell window and run `setup.ps1` again.
- **VoiceTo's install stopped part-way** (a dropped connection during the model download).
  Run `VoiceTo\install.ps1` again; it carries on from what is already downloaded.
- **MarkIt's `Draftmark.exe` is blocked or has gone**, for example with "An Application
  Control policy has blocked this file". Smart App Control, a Defender attack-surface-reduction
  rule (common on work PCs) or another antivirus can block or remove the freshly built,
  unsigned program. MarkIt still works from snips, the clipboard and image files; STL and
  Onshape views and **Get an agent to add images** need it. Tell the person; do not rebuild
  it again and again, and do not change any security setting.
- **A tool could not be fetched.** Check the network and that `git` works, then run
  `setup.ps1` again; it skips the folders that are already there.

## 5. Things to tell the person, and things not to do

- **Microphone:** VoiceTo and RecordAll need Windows to allow desktop apps to use
  the microphone (Settings, Privacy & security, Microphone).
- **VoiceTo at sign-in:** `VoiceTo\install.ps1 -Startup -NoModels` adds it to Startup.
- **Recording calls:** they should tell the people on a call that it is being recorded.
- **Where their files go:** everything the tools save for them is in
  `Documents\Productivity Tools`, not in the program folders. `Meetings` holds each call's
  recording, transcript and summary; `Hours` holds ProjectTrack's `hours.json` and its
  exports. Tell them this, so they can find a transcript later. VoiceTo's settings are in
  `%APPDATA%\VoiceTo`.
- **That data is theirs and stays on the PC.** Never commit, upload or paste it anywhere.
- **Nothing here needs administrator rights**, apart from what winget itself asks for. Do not
  run the scripts as administrator.
- **To update later:** `git pull` in each of the five folders, then run `setup.ps1` again.
- **To remove it:** delete the suite folder and the desktop icon. VoiceTo's settings are in
  `%APPDATA%\VoiceTo`, its log in `%LOCALAPPDATA%\VoiceTo`, and the speech models in
  `%USERPROFILE%\.cache\huggingface\hub`. Leave `Documents\Productivity Tools` alone unless
  the person asks: it holds their meetings and hours.

Each tool's own `README.md` says how to use it and how it works.
