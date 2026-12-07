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
    assert tools.voiceto_status(True) == ("Running in the tray", True)
    assert tools.voiceto_status(False) == ("Not running · click to start", False)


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
