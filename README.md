# Productivity Tools

A small suite of Windows desktop tools, and the one window that lists them with their live
state. Everything runs on your own PC. Built for Windows 11 with Python 3.12 and not tried on
anything else.

![The launcher, with the clock running and a call being recorded](preview.png)

| Tool | What it does |
|---|---|
| Productivity Tools (this folder) | The launcher: one row per tool, showing what it is doing. Click a row to open that tool. |
| [MarkIt](https://github.com/Imhasly/markit) | Marks up a snip of your CAD window as a numbered change request for an agent. |
| [VoiceTo](https://github.com/Imhasly/voiceto) | Push-to-talk dictation into any app, fully offline. |
| [RecordAll](https://github.com/Imhasly/recordall) | Records a call in any app: your microphone and the PC's own sound. A transcript on request, made offline. |
| [ProjectTrack](https://github.com/Imhasly/projecttrack) | Count-up clocks for hours worked, one per project. |

Each tool has its own repository and its own README: the names above link to them. Installing
from this page gets all five. To take only one, see [Just one tool](#just-one-tool).

## Install
**Nearly all of the download is two AI models, about 4.3 GB together.** They are fetched once
from Hugging Face and then run on your own PC, which is how dictation and transcripts work
offline:

- **NVIDIA Parakeet TDT 0.6B v3**, about 3.2 GB: the speech recognition, for VoiceTo's
  dictation and RecordAll's transcripts. It is fetched in two precisions, an accurate one and
  a faster one, as
  [the ONNX conversion that istupakov publishes](https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx/tree/main).
- **Qwen2.5 1.5B Instruct**, about 1.1 GB: a small language model that tidies up what you
  dictate with VoiceTo. It is
  [one file that Qwen publishes](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/blob/main/qwen2.5-1.5b-instruct-q4_k_m.gguf).

**The quick way.** Paste this one line into PowerShell:

    irm https://raw.githubusercontent.com/Imhasly/productivity-tools/main/install.ps1 | iex

It installs Git and Python 3.12 if they are missing, puts the suite in `Productivity Tools
Suite` in your user folder, fetches the five tools, installs what they need and puts a
**Productivity tools** icon on the desktop. [`install.ps1`](install.ps1) is short; read it
first if you like to know what a pasted command does.

**With an AI agent** (Claude Code or similar). Point it at this repository and ask it to set
the suite up, or only the tool you want. [`AGENTS.md`](AGENTS.md) gives it the steps, the
checks and what to ask you first. It needs to be an agent that can run commands on your PC;
a chat window alone cannot install anything.

**By hand.**
1. Install Python 3.12 (python.org) and Git.
2. Make a folder for the suite and clone this repository into it as `Productivity Tools`:

       git clone https://github.com/Imhasly/productivity-tools.git "Productivity Tools"

3. Run the setup script:

       powershell -ExecutionPolicy Bypass -File ".\Productivity Tools\setup.ps1" -Install

   It fetches the other four tools beside this folder (skipping any already there), puts a
   **Productivity tools** icon on the desktop, and installs what the tools need that is
   missing: Pillow, ReportLab (for meeting summaries), ffmpeg, VoiceTo's own environment and
   the two models (the large download) and MarkIt's CAD capture program. Without `-Install` it
   only lists what is missing, with the command for each.

The launcher finds the other tools by folder name, side by side with this one:
`ProjectTrack`, `RecordAll`, `VoiceTo` and `MarkIt`. RecordAll and the
tests run on VoiceTo's own Python environment (`VoiceTo\.venv`, made by VoiceTo's
`install.ps1`); the launcher, ProjectTrack and MarkIt run on the installed Python,
which needs Pillow.

### Just one tool
MarkIt, ProjectTrack and VoiceTo each run on their own, without the launcher and without the
other tools. Install Python 3.12 and Git first (step 1 of **By hand**). Then paste the lines
for the tool you want into PowerShell. The tool goes into a folder of its own name in your
user folder.

**MarkIt** (under 1 MB, no models):

    git clone https://github.com/Imhasly/markit.git "$HOME\MarkIt"
    py -3.12 -m pip install Pillow
    pyw -3.12 "$HOME\MarkIt\MarkIt.pyw"

**ProjectTrack** (under 1 MB, no models):

    git clone https://github.com/Imhasly/projecttrack.git "$HOME\ProjectTrack"
    py -3.12 -m pip install Pillow
    pyw -3.12 "$HOME\ProjectTrack\projecttrack.py"

The last line of each starts the tool: paste it into PowerShell whenever you want to open the
tool again. MarkIt works at once with snips, pasted images and image files; for STL and
Onshape views, build its capture program as
[its README](https://github.com/Imhasly/markit#build-from-source) says.

**VoiceTo** (the two models above, about 4.3 GB, are its download):

    git clone https://github.com/Imhasly/voiceto.git "$HOME\VoiceTo"
    powershell -ExecutionPolicy Bypass -File "$HOME\VoiceTo\install.ps1" -Desktop

The second line installs it and puts a **VoiceTo** icon on the desktop, which starts it.

**RecordAll** does not run on its own: it runs on VoiceTo's Python environment, uses VoiceTo's
speech recognition for transcripts and takes its look from the launcher's folder. Install the
whole suite for it. Beside VoiceTo's download, the other tools add almost nothing.

With an AI agent, ask for only the tool you want: [`AGENTS.md`](AGENTS.md) has those steps
too, and the agent can put an icon for MarkIt or ProjectTrack on your desktop.

## Use
- **Your files:** what the tools save for you is in `Documents\Productivity Tools`:
  `Meetings` (each call's recording, transcript and summary, in a folder named for its date
  and time), `Hours` (ProjectTrack's record and its exports) and `MarkIt` (its MarkIts and
  the packets it exports). Until 7 December 2026 MarkIt kept those in its own folder, in
  `MarkIt\Reviews`, `MarkIt\StudioData` and `MarkIt\Exports`; once updated, it moves them to
  Documents the next time it opens. Before deleting a suite folder installed before then,
  check that those three folders are gone, or move what is in them.
- **Open:** double-click **Productivity tools** on the desktop.
- **MarkIt** row: shows whether MarkIt is open. Click to open it (or bring it to the front).
- **VoiceTo** row: shows whether VoiceTo is running in the tray. Click to start it if not.
  While it runs the row says how to dictate, `On · hold Caps Lock to dictate`, naming the key
  that is set in VoiceTo's own settings.
- **RecordAll** row: click to start recording; while recording it shows the time, and
  a click stops and saves.
- **ProjectTrack** row: shows the total and "running" or "paused" (the running project's
  name and time when the clock has several projects). Click to open the clock
  (or bring it to the front).
- Drag the card to move it; – minimises, × closes. Closing it does not close the tools.

## How it works
- `tools.py`: the window. Once a second it reads the other tools' window titles (the clock's
  reads "2 h 19 min · running · ProjectTrack", the recorder's "Recording 12:34 ·
  RecordAll"), the clock's saved total in `Documents\Productivity Tools\Hours\hours.json`, and whether VoiceTo's
  and MarkIt's single-instance markers exist. MarkIt names its marker after its own folder, so
  the launcher works the same name out for `..\MarkIt`. The key named in VoiceTo's row is read
  from VoiceTo's settings, `%APPDATA%\VoiceTo\config.toml`. A click starts the tool with `pythonw`:
  VoiceTo and RecordAll on VoiceTo's environment, the others on the installed Python. When a
  tool's folder or that Python is missing, its row says so (`Not installed · run setup.ps1`,
  `Not set up · run setup.ps1`) and a click on it does nothing.
- `ui.py` also says where saved files go (`saved_files`): the Documents folder as Windows
  reports it, so a Documents folder that has been moved is followed.
- `ui.py`: the shared look, used by this window and by RecordAll: the dark
  frameless card (taskbar button, minimise, rounded corners, drag) and smooth drawing with
  Pillow. ProjectTrack was built first and still carries its own copy of the same code.
- Run with the installed Python (`pythonw`), which has Pillow. `tools.ico` is the desktop icon.
- `setup.ps1`: fetches the other tools, checks what they need and makes the desktop icon.
  `install.ps1`: the one pasted line, which gets Git, Python and this folder and then runs
  `setup.ps1`. `AGENTS.md`: the same install written as steps for an AI agent.
- Tests: `"..\VoiceTo\.venv\Scripts\python.exe" -m pytest tests`

## Not done
- Adding another tool means adding one entry to the list in `tools.py` and a status function,
  and making the card one row taller (`H`).
- ProjectTrack has not been moved onto `ui.py`.
- `install.ps1` and `setup.ps1` fetch all five tools: there is no choosing among them. One
  tool on its own is fetched by hand (**Just one tool**), and MarkIt and ProjectTrack then
  have no desktop icon unless one is made for them.
- `install.ps1` and `setup.ps1` have been run on the PC the tools were built on, not yet on a
  clean one: there, Git, Python, ffmpeg and the two models were already present.

Built November 2026; MarkIt's row added December 2026. MIT licence: see `LICENSE`.
