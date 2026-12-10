# Setting up Productivity Tools: instructions for an AI agent

You are helping someone install this suite on their own Windows 11 PC. Work through the
sections in order, in PowerShell. Each step says what you should see. If a step fails twice,
stop and tell the person what happened; do not improvise around it.

The launcher belongs at `<suite>\Productivity Tools`, inside the suite folder you agree on in
section 1. A copy of this repository cloned somewhere else just to read this file is not the
install: do not run `setup.ps1` from it (it refuses to run from a folder with any other name),
and do not fetch the other tools beside it.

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

If the person wants only one of the tools and not the suite, go by section 2c: MarkIt,
ProjectTrack and VoiceTo each run on their own. RecordAll does not.

## 1. Ask the person first

Get a clear yes to each of these before you run anything:

1. **Where the suite goes.** The default is `Productivity Tools Suite` in their user folder.
   It must be a folder they can write to without administrator rights (not `Program Files`).
2. **What will be installed.** Say it plainly:
   - Git and Python 3.12, if missing (installed with winget; Windows may show a prompt that
     only they can approve).
   - Pillow, ReportLab (for meeting summaries as PDFs) and ffmpeg.
   - VoiceTo's own Python environment (about 250 MB of packages) and its two AI models
     (about 4.3 GB together, downloaded once from Hugging Face). This is the long part: 20
     to 60 minutes, depending on the connection. Tell the person what the size is for: the
     two run on their own PC from then on, which is how dictation and transcripts work
     offline. Name them:
     - **NVIDIA Parakeet TDT 0.6B v3**, about 3.2 GB, from
       `istupakov/parakeet-tdt-0.6b-v3-onnx` (an ONNX conversion of NVIDIA's model): the
       speech recognition, for VoiceTo's dictation and RecordAll's transcripts. It is fetched
       in two precisions, an accurate one and a faster one.
     - **Qwen2.5 1.5B Instruct**, about 1.1 GB, from `Qwen/Qwen2.5-1.5B-Instruct-GGUF`: a
       small language model that tidies up what is dictated with VoiceTo.
   - A **Productivity tools** icon on their desktop.
3. **If they do not want the 4.3 GB download:** VoiceTo will not work, and neither will the
   RecordAll, which runs on VoiceTo's environment. ProjectTrack, MarkIt and the
   launcher still work. In that case use the steps in section 2b, do not run VoiceTo's
   installer, and do not use `-Install`.
4. **If they want only one tool, not the suite:** agree the folder as in 1, then say what
   that one tool needs, which section 2c lists, and get the same clear yes.

## How long it takes, and how to wait for it

Everything is quick except VoiceTo's install, which downloads about 4.3 GB and loads each
model once. It can run for 20 to 60 minutes, far longer than the few minutes after which most
agents stop a command. So:

- Start the long step as a background or long-running command (in Claude Code, a background
  command), and wait for it to end. Do not run it in the foreground with a short time-out.
- If you cannot run a command in the background, start it on its own with its output in a
  log file, then read the log every few minutes until it ends with one of the lines below:

      Start-Process powershell -WindowStyle Hidden -ArgumentList '-ExecutionPolicy Bypass -File "<suite>\VoiceTo\install.ps1"' -RedirectStandardOutput "<suite>\voiceto-install.log" -RedirectStandardError "<suite>\voiceto-install.err"

- It has finished when the command has exited. `setup.ps1` then ends with either
  `Everything is in place.` or a `Still to do:` list. VoiceTo's own installer ends with
  `Done. Start VoiceTo with run.bat ...` (and a `Config:` line) and exit code 0 when it
  worked, and with exit code 1 and lines saying what failed when it did not (usually
  `VoiceTo is NOT installed: ...`, or `Python 3.12 was not found: ...`).
- Running it again is safe: the tools already fetched are skipped, pip keeps what is
  installed, and the model download carries on from what is already on disk.

The step-by-step route (2b) suits an agent better: its short steps run in the foreground and
you see each result, and only VoiceTo's installer has to run in the background. The one
command (2a) is meant for a person pasting it into PowerShell; if you use it, run it in the
background.

## 2a. Install with one command

    irm https://raw.githubusercontent.com/Imhasly/productivity-tools/main/install.ps1 | iex

To use a different suite folder, set it first: `$env:PRODUCTIVITY_TOOLS = "D:\Tools"`.

You should see `fetching` lines for the five tools, pip and model-download output for
VoiceTo, and finally (followed by the suite's folder):

    Everything is in place.  Open Productivity tools from the desktop.

If it ends with `Still to do:` instead, go to section 4.

## 2b. Or install step by step

1. Check what is there:

       git --version
       py -3.12 --version

   Install whichever is missing:

       winget install --id Git.Git -e --source winget --accept-source-agreements --accept-package-agreements
       winget install --id Python.Python.3.12 -e --source winget --accept-source-agreements --accept-package-agreements

   A program installed now is not found by a shell that was already open. A person would
   open a new PowerShell window; you load the new PATH into your shell instead (in front of
   each of the next commands, joined with `;`, if your shell does not keep it from one
   command to the next). `setup.ps1` does this for itself.

       $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")

2. Make the suite folder and fetch the launcher into it (replace `<suite>`):

       New-Item -ItemType Directory -Force "<suite>"
       git clone https://github.com/Imhasly/productivity-tools.git "<suite>\Productivity Tools"

3. Run the setup script without `-Install`. It takes a minute or two: it fetches the other
   four tools, makes the desktop icon and lists what is missing, with the command for each:

       powershell -ExecutionPolicy Bypass -File "<suite>\Productivity Tools\setup.ps1"

4. Run the listed commands the person agreed to. Run the short ones directly. Run VoiceTo's
   installer as a background command and wait for it (see above):

       powershell -ExecutionPolicy Bypass -File "<suite>\VoiceTo\install.ps1"

   Then run `setup.ps1` again: it should end with `Everything is in place.` Instead of running
   the commands one by one, you can also run `setup.ps1` with `-Install` as a background
   command; it runs them all.

## 2c. Or install one tool on its own

This is for a person who asked for one tool and not the suite. MarkIt, ProjectTrack and
VoiceTo each run without the launcher and without the other tools; for two of them, do each.
Fetch only that tool's repository. Do not run this repository's `install.ps1` or `setup.ps1`:
they fetch all five.

Put the tool in the folder you agreed on, under its folder name from the table at the top.
Check Git and Python 3.12 as in step 1 of section 2b. Then (replace `<suite>`):

- **MarkIt** needs Pillow. It is under 1 MB and uses no models.

      git clone https://github.com/Imhasly/markit.git "<suite>\MarkIt"
      py -3.12 -m pip install Pillow
      powershell -ExecutionPolicy Bypass -File "<suite>\MarkIt\Build.ps1"
      pyw -3.12 "<suite>\MarkIt\MarkIt.pyw"

  The third line builds its CAD capture program. It should end with exit code 0, and
  `Draftmark.exe` is then in MarkIt's folder. If Windows blocks or removes that program, see
  section 4: MarkIt still works from snips, the clipboard and image files. The last line
  starts MarkIt. You should see a window titled `MarkIt`, with an example open in it.

- **ProjectTrack** needs Pillow. It is under 1 MB and uses no models.

      git clone https://github.com/Imhasly/projecttrack.git "<suite>\ProjectTrack"
      py -3.12 -m pip install Pillow
      pyw -3.12 "<suite>\ProjectTrack\projecttrack.py"

  The last line starts it. You should see a small dark card with a clock on it; its taskbar
  title reads `0 h 00 min · paused · ProjectTrack`.

- **VoiceTo** makes its own Python environment (about 250 MB of packages) and downloads the
  two models (about 4.3 GB). Tell the person so and name the models, as in section 1.

      git clone https://github.com/Imhasly/voiceto.git "<suite>\VoiceTo"
      powershell -ExecutionPolicy Bypass -File "<suite>\VoiceTo\install.ps1" -Desktop

  Run the second line as a background command and wait for it (see "How long it takes"). It
  should end with `Done. Start VoiceTo with run.bat ...` and exit code 0. `-Desktop` puts a
  **VoiceTo** icon on the desktop. Tell the person: double-click that icon; the first time,
  its Settings window opens; after that it sits in the system tray, and holding **Caps Lock**
  dictates into whatever app has the keyboard. Section 5 has what to say about the microphone
  and about starting it at sign-in.

- **RecordAll** does not run on its own. It runs on VoiceTo's Python environment, uses
  VoiceTo's speech recognition for transcripts and takes its look from this repository's
  folder, so it needs `VoiceTo` and `Productivity Tools` beside it, and ffmpeg. For RecordAll,
  install the suite: beside VoiceTo's download, MarkIt and ProjectTrack add under 2 MB.

MarkIt and ProjectTrack have no installer, so nothing has put an icon on the desktop, and
without one the person has to paste the last line above every time. Offer them an icon. For
MarkIt:

    $python = & py.exe -3.12 -c "import sys; print(sys.executable)"
    $link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath("Desktop")) "MarkIt.lnk"))
    $link.TargetPath = Join-Path (Split-Path $python -Parent) "pythonw.exe"
    $link.Arguments = '"<suite>\MarkIt\MarkIt.pyw"'
    $link.WorkingDirectory = "<suite>\MarkIt"
    $link.IconLocation = "<suite>\MarkIt\src\Draftmark.ico,0"
    $link.Save()

For ProjectTrack it is the same with `ProjectTrack.lnk`,
`"<suite>\ProjectTrack\projecttrack.py"`, `<suite>\ProjectTrack` and
`<suite>\ProjectTrack\clock.ico,0`.

Section 3 checks the suite; for one tool, the checks are the ones given above. What the tool
saves for the person is in `Documents\Productivity Tools`, as section 5 says. To update it
later: `git pull` in its folder. For MarkIt, close it first and run `Build.ps1` again
afterwards; for VoiceTo, quit it from the tray and start it again. To add the rest of the
suite later, fetch this repository into the same folder as `Productivity Tools` (step 2 of
section 2b) and run its `setup.ps1`: it skips the tools that are already there.

## 3. Check that it worked

1. All five folders exist in the suite folder, and `setup.ps1` ends with
   `Everything is in place.` It checks that VoiceTo's package and speech engine import in
   its environment and that its two models are on disk.

   If the person turned down the 4.3 GB download, `setup.ps1` keeps listing VoiceTo under
   `Still to do:`. That is expected: do not use `-Install` to clear it. The VoiceTo and
   RecordAll rows on the card then read `Not set up · run setup.ps1`, and the tests in step 2
   cannot run, because they use VoiceTo's environment; skip them.
2. Run the tests. From each of `Productivity Tools`, `ProjectTrack` and `RecordAll`:

       & "..\VoiceTo\.venv\Scripts\python.exe" -m pytest tests -q

   and from `VoiceTo`:

       & ".venv\Scripts\python.exe" -m pytest -q

   Everything should pass. RecordAll reports one skipped test, which is expected:
   its summary tests need ReportLab, which VoiceTo's environment does not have.
3. Ask the person to double-click **Productivity tools** on the desktop. A dark card with
   four rows appears: MarkIt, VoiceTo, RecordAll, ProjectTrack. Clicking a row opens
   that tool. A row that reads `Not installed · run setup.ps1` or `Not set up · run setup.ps1`
   belongs to a tool whose folder or environment is missing; a click on it does nothing.
4. Tell them how VoiceTo starts: click its row. The first time, its Settings window opens.
   After that it sits in the system tray; holding **Caps Lock** dictates into whatever app
   has the keyboard. Its row on the card says so while it runs: `On · hold Caps Lock to dictate`.

## 4. If something is still to do

`setup.ps1` ends with a `Still to do:` list, each item with the command that fixes it.
Run the command, then run `setup.ps1` again. The usual causes:

- **ffmpeg or Python is listed although it was just installed.** `setup.ps1` reads the PATH
  afresh each time it runs, so it finds a finished install. If it still lists it, the install
  did not finish: run the winget command again and read what it prints (Windows may have
  shown a prompt that was turned down).
- **RecordAll says ffmpeg was not found right after an install that added it** (the recording
  stays as two WAV files, or a transcript fails with "ffmpeg is needed to read the recording
  but was not found"). Programs started from the desktop may not see the new PATH until the
  person signs out of Windows and in again. Ask them to do that once.
- **VoiceTo is only half installed** (for example a dropped connection during the model
  download). The list says what is missing. Run its installer again, as a background command:
  `powershell -ExecutionPolicy Bypass -File "<suite>\VoiceTo\install.ps1"`. It carries on
  from what is already downloaded.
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
- **VoiceTo at sign-in:**
  `powershell -ExecutionPolicy Bypass -File "<suite>\VoiceTo\install.ps1" -Startup -NoModels`
  adds it to Startup.
- **ffmpeg, if this install added it:** ask them to sign out of Windows and in again once
  before they record a call. RecordAll, started from the desktop, may not find ffmpeg until
  then.
- **Recording calls:** they should tell the people on a call that it is being recorded.
- **Where their files go:** what the tools save for them is in `Documents\Productivity Tools`:
  `Meetings` holds each call's recording, transcript and summary; `Hours` holds
  ProjectTrack's `hours.json` and its exports; `MarkIt` holds its MarkIts and the packets it
  exports. Tell them this, so they can find a transcript or an export later.
  VoiceTo's settings are in `%APPDATA%\VoiceTo`.
- **Meeting summaries:** RecordAll's `summary.py` lays a meeting summary out as a PDF. It
  runs on the installed Python and needs ReportLab, which `setup.ps1` installs.
- **That data is theirs and stays on the PC.** Never commit, upload or paste it anywhere.
- **Nothing here needs administrator rights**, apart from what winget itself asks for. Do not
  run the scripts as administrator.
- **To update later:** ask the person to close MarkIt, `git pull` in each of the five folders,
  then run `setup.ps1` again. When an update has changed the source of MarkIt's CAD capture
  program, `setup.ps1` lists that program to be built again. Build it: it and the editor must
  come from the same version of MarkIt to save in the same place.
- **To remove it:** look in the suite's `MarkIt` folder first. If it still holds `Reviews`,
  `StudioData` or `Exports`, they are from before MarkIt saved in Documents, and deleting the
  suite folder deletes them. If the person wants to keep their MarkIts, copy what is in each
  into the folder of the same name in `Documents\Productivity Tools\MarkIt`, replacing nothing
  that is already there. For each of the three that is there, as here for `Reviews`:

      robocopy "<suite>\MarkIt\Reviews" "$([Environment]::GetFolderPath('MyDocuments'))\Productivity Tools\MarkIt\Reviews" /E /XC /XN /XO

  robocopy's exit codes below 8 mean it worked. Check that the copies are there. Then delete
  the suite folder and the desktop icon. VoiceTo's settings are in `%APPDATA%\VoiceTo`, its
  log in `%LOCALAPPDATA%\VoiceTo`, and the two models in the Hugging Face cache:
  `%USERPROFILE%\.cache\huggingface\hub`, or the folder `HF_HUB_CACHE` names, or `hub`
  inside the folder `HF_HOME` names, if the person has set either. They are the folders
  `models--istupakov--parakeet-tdt-0.6b-v3-onnx` and
  `models--Qwen--Qwen2.5-1.5B-Instruct-GGUF`. That cache can hold other programs' models too,
  and another program may use these same two: ask the person whether they want the space
  back, and if they do, delete only those two folders. Leave `Documents\Productivity Tools`
  alone unless the person asks: it holds their meetings, hours and MarkIts.

Each tool's own `README.md` says how to use it and how it works.
