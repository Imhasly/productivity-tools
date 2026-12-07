import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import tools

OTHER = ["Inbox - Mail", "Productivity Tools", ""]


def test_open_clock_is_read_from_its_window_title():
    titles = [*OTHER, "2 h 19 min · running · ProjectTrack"]
    assert tools.clock_status(titles, {"shown": "9 h 00 min"}) == ("2 h 19 min · running", True)
    assert tools.clock_status(["0 h 05 min · paused · ProjectTrack"], {}) == ("0 h 05 min · paused", False)
    # with several projects the clock puts the running one's name first
    assert tools.clock_status(["Alpha 2 h 19 min · running · ProjectTrack"], {}) == ("Alpha 2 h 19 min · running", True)


def test_closed_clock_shows_the_saved_total():
    assert tools.clock_status(OTHER, {"shown": "7 h 35 min"}) == ("7 h 35 min · click to open", False)
    assert tools.clock_status(OTHER, {}) == ("0 h 00 min · click to open", False)


def test_recorder_states():
    assert tools.recorder_status(OTHER) == ("Not recording · click to start", False)
    assert tools.recorder_status(["Recording 12:34 · RecordAll"]) == ("Recording 12:34 · click to stop", True)
    assert tools.recorder_status(["Saving · RecordAll"]) == ("Saving", True)


def test_voiceto_states():
    assert tools.voiceto_status(False) == ("Not running · click to start", False)
    # while it runs, the row says how to dictate: nothing else on screen does
    assert tools.voiceto_status(True) == ("On · hold Caps Lock to dictate", True)
    assert tools.voiceto_status(True, "ctrl+alt+v") == ("On · hold Ctrl + Alt + V to dictate", True)
    assert tools.voiceto_status(True, "f13", "toggle") == ("On · press F13 to dictate", True)
    # a key kept as a number has no name to show, and a long name would not fit the row
    assert tools.voiceto_status(True, "vk:0x7C") == ("On · hold your key to dictate", True)
    assert tools.voiceto_status(True, "ctrl+shift+alt+f12") == ("On · hold your key to dictate", True)
    assert tools.voiceto_status(True, "ctrl+alt+v", "toggle") == ("On · press your key to dictate", True)


def test_voiceto_key_is_read_from_its_settings(tmp_path):
    settings = tmp_path / "config.toml"
    assert tools.voiceto_key(settings) == ("caps lock", "hold")  # no settings yet: VoiceTo's own defaults
    settings.write_text('[hotkeys]\ntranscribe = "scroll lock"\nmode = "toggle"\n', encoding="utf-8")
    assert tools.voiceto_key(settings) == ("scroll lock", "toggle")
    settings.write_text("[engine]\ncpu_threads = 0\n", encoding="utf-8")
    assert tools.voiceto_key(settings) == ("caps lock", "hold")
    settings.write_text("not = [toml", encoding="utf-8")  # a file that cannot be read as settings
    assert tools.voiceto_key(settings) == ("caps lock", "hold")


def test_markit_states():
    assert tools.markit_status(True) == ("Open · click to bring forward", True)
    assert tools.markit_status(False) == ("Not open · click to start", False)


def test_a_tool_that_cannot_start_says_so():
    assert tools.setup_status(True, True) is None
    assert tools.setup_status(False, True) == "Not installed · run setup.ps1"
    assert tools.setup_status(False, False) == "Not installed · run setup.ps1"
    assert tools.setup_status(True, False) == "Not set up · run setup.ps1"


def test_a_tool_is_checked_for_its_folder_and_python(tmp_path):
    python = tmp_path / "VoiceTo" / ".venv" / "Scripts" / "pythonw.exe"
    tool = tools.Tool("voiceto", "VoiceTo", "", "", [str(python), "-m", "voiceto"], tmp_path / "VoiceTo")
    assert tool.problem() == "Not installed · run setup.ps1"
    python.parent.mkdir(parents=True)
    assert tool.problem() == "Not set up · run setup.ps1"
    python.write_bytes(b"")
    assert tool.problem() is None


def test_markit_marker_is_named_for_its_folder():
    here = tools.markit_mutex(Path(r"C:\Tools\MarkIt"))
    assert here == tools.markit_mutex(Path(r"c:\tools\markit"))  # MarkIt compares folders without case
    assert here != tools.markit_mutex(Path(r"C:\Other\MarkIt"))
    assert here.startswith("Local\\DraftmarkStudioDesktop-") and len(here.rsplit("-", 1)[1]) == 16


def test_rows_do_not_overlap_and_fit_the_card():
    assert tools.row_y(1) - tools.row_y(0) == tools.ROW_H + tools.ROW_GAP
    assert tools.row_y(3) + tools.ROW_H <= tools.H
