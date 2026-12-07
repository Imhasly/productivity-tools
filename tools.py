"""Productivity Tools: one desktop window listing the desktop tools, each with its live state.
Click a row to open that tool (or, for RecordAll, to start or stop a recording).

Started by the "Productivity tools" desktop shortcut with pythonw (no console).
"""

from __future__ import annotations

import ctypes
import hashlib
import json
import os
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import ui

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
VOICETO_PYTHON = WORKSPACE / "VoiceTo" / ".venv" / "Scripts" / "pythonw.exe"
CLOCK_STATE = ui.saved_files("Hours", "hours.json")  # ProjectTrack keeps its hours in Documents
VOICETO_MUTEX = "Local\\VoiceTo.single-instance"  # VoiceTo holds this while it runs
VOICETO_SETTINGS = Path(os.environ.get("APPDATA", ""), "VoiceTo", "config.toml")  # its keys are in it
MARKIT = WORKSPACE / "MarkIt"

W, H = 300, 366
ROW_X0, ROW_X1, ROW_H, ROW_GAP, FIRST_ROW_Y = 14, 286, 70, 8, 48


@dataclass
class Tool:
    key: str
    name: str
    symbol: str  # a character of Windows' icon font
    colour: str
    command: list[str]
    folder: Path

    def problem(self) -> str | None:
        """What stops the tool from starting, as its row says it, or None."""
        return setup_status(self.folder.is_dir(), Path(self.command[0]).is_file())


# -- what each tool is doing (pure: easy to test) ------------------------------------------------


def clock_status(titles: list[str], saved: dict) -> tuple[str, bool]:
    """The row's second line and whether the tool is active.  The open clock's window title
    reads "2 h 19 min · running · ProjectTrack"; a closed clock's total is in hours.json."""
    for title in titles:
        if title.endswith(" · ProjectTrack") and title.count(" · ") == 2:
            total, state, _name = title.split(" · ")
            return f"{total} · {state}", state == "running"
    return f"{saved.get('shown', '0 h 00 min')} · click to open", False


def recorder_status(titles: list[str]) -> tuple[str, bool]:
    """The recorder's window title reads "Recording 12:34 · RecordAll"."""
    for title in titles:
        if title.endswith(" · RecordAll"):
            state = title.removesuffix(" · RecordAll")
            return (f"{state} · click to stop", True) if state.startswith("Recording") else (state, True)
    return "Not recording · click to start", False


def voiceto_status(running: bool, key: str = "caps lock", mode: str = "hold") -> tuple[str, bool]:
    """While VoiceTo runs its row says how to dictate, which nothing else on screen does.
    `key` and `mode` are as VoiceTo's settings spell them: "caps lock", "ctrl+alt+v"; "hold"
    (speak while the key is down) or "toggle" (a press starts, a press stops)."""
    if not running:
        return "Not running · click to start", False
    how = "press" if mode == "toggle" else "hold"
    name = " + ".join(" ".join(part.split()).title() for part in key.split("+"))
    text = f"On · {how} {name} to dictate"
    if ":" in key or not name or len(text) > 35:  # a key kept as a number, or too long for the row
        text = f"On · {how} your key to dictate"
    return text, True


def voiceto_key(settings: Path = VOICETO_SETTINGS) -> tuple[str, str]:
    """The key that dictates and how it is used, from VoiceTo's settings; VoiceTo's own
    defaults when it has none yet or they cannot be read."""
    try:
        hotkeys = tomllib.loads(settings.read_text(encoding="utf-8")).get("hotkeys")
    except (OSError, ValueError):
        hotkeys = None
    if not isinstance(hotkeys, dict):
        hotkeys = {}
    return str(hotkeys.get("transcribe", "caps lock")), str(hotkeys.get("mode", "hold"))


def markit_status(running: bool) -> tuple[str, bool]:
    return ("Open · click to bring forward", True) if running else ("Not open · click to start", False)


def setup_status(folder_found: bool, python_found: bool) -> str | None:
    """The row's second line when the tool cannot be started: its folder is not beside the
    launcher, or the Python it runs on (VoiceTo's environment, for VoiceTo and RecordAll) is
    missing.  None when it can be started."""
    if not folder_found:
        return "Not installed · run setup.ps1"
    if not python_found:
        return "Not set up · run setup.ps1"
    return None


def markit_mutex(folder: Path = MARKIT) -> str:
    """MarkIt names its single-instance marker after its own folder (see main() in its
    studio\\desktop.py), so that two copies of it can run side by side."""
    return "Local\\DraftmarkStudioDesktop-" + hashlib.sha256(str(folder).casefold().encode()).hexdigest()[:16]


# -- looking at the laptop ---------------------------------------------------------------------------


def window_titles() -> list[str]:
    user32, titles = ctypes.windll.user32, []

    @ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)
    def each(handle, _extra):
        text = ctypes.create_unicode_buffer(200)
        if user32.GetWindowTextW(ctypes.c_void_p(handle), text, 200):
            titles.append(text.value)
        return 1

    user32.EnumWindows(each, None)
    return titles


def marker_exists(mutex: str) -> bool:
    """Whether a tool that holds this single-instance marker is open."""
    kernel32 = ctypes.windll.kernel32
    kernel32.OpenMutexW.restype = ctypes.c_void_p
    kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    handle = kernel32.OpenMutexW(0x00100000, False, mutex)  # SYNCHRONIZE: just "does it exist"
    if handle:
        kernel32.CloseHandle(handle)
    return bool(handle)


def saved_clock() -> dict:
    try:
        state = json.loads(CLOCK_STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


# -- the window --------------------------------------------------------------------------------------


def row_y(index: int) -> int:
    return FIRST_ROW_Y + index * (ROW_H + ROW_GAP)


def icon(px: int = 256):
    """Three bars: the launcher's mark, from when it listed three tools."""

    def painter(draw, s):
        ui.circle(draw, px * s / 2, px * s / 2, px * s / 2, fill=ui.CARD)
        for index, colour in enumerate((ui.ACCENT, ui.BLUE, ui.RED)):
            y = px * (0.31 + 0.19 * index)
            draw.rounded_rectangle([px * 0.27 * s, (y - px * 0.055) * s, px * 0.73 * s, (y + px * 0.055) * s],
                                   radius=px * 0.055 * s, fill=colour)  # fmt: skip

    return ui.paint(1, px, px, painter)


class Window:
    def __init__(self, show_requested) -> None:
        self.show_requested = show_requested
        self.tools = [
            Tool("markit", "MarkIt", "", ui.GREEN,
                 [sys.executable, str(MARKIT / "MarkIt.pyw")], MARKIT),
            Tool("voiceto", "VoiceTo", "", ui.BLUE,
                 [str(VOICETO_PYTHON), "-m", "voiceto"], WORKSPACE / "VoiceTo"),
            Tool("recorder", "RecordAll", "", ui.RED,
                 [str(VOICETO_PYTHON), str(WORKSPACE / "RecordAll" / "recorder.py")], WORKSPACE / "RecordAll"),
            Tool("clock", "ProjectTrack", "", ui.ACCENT,
                 [sys.executable, str(WORKSPACE / "ProjectTrack" / "projecttrack.py")], WORKSPACE / "ProjectTrack"),
        ]  # fmt: skip
        self.card = card = ui.Card(W, H, on_close=self.close)
        card.root.title("Productivity Tools")
        card.icon(icon(64))
        k = card.k

        def rows(draw, s, fill, badge, only=None):
            for index in range(len(self.tools)):
                if only in (None, index):
                    y = row_y(index)
                    draw.rounded_rectangle([ROW_X0 * s, y * s, ROW_X1 * s, (y + ROW_H) * s], radius=16 * s, fill=fill)
                    ui.circle(draw, 50 * s, (y + ROW_H / 2) * s, 20 * s, fill=badge)

        card.image(ui.paint(k, W, H, lambda draw, s: rows(draw, s, ui.DISC, ui.UNLIT), ui.CARD))
        card.header("Productivity Tools")
        self.lit, self.status = {}, {}
        for index, tool in enumerate(self.tools):
            y = row_y(index)
            self.lit[tool.key] = card.image(  # the row as it looks under the mouse
                ui.paint(k, W, H, lambda draw, s, index=index: rows(draw, s, ui.RAISED, ui.EDGE, index)),
                crop=True, state="hidden",
            )  # fmt: skip
            card.text(50, y + ROW_H / 2, ui.SYMBOLS, 17, tool.colour, text=tool.symbol)
            card.text(84, y + 26, "Bahnschrift SemiBold", 16, ui.TEXT, text=tool.name, anchor="w")
            self.status[tool.key] = card.text(84, y + 47, "Bahnschrift", 11.5, ui.DIM, anchor="w")
            card.text(264, y + ROW_H / 2, ui.SYMBOLS, 10, ui.DIM, text="")  # chevron
            card.areas[tool.key] = lambda x, py, y=y: ROW_X0 <= x <= ROW_X1 and y <= py <= y + ROW_H
        card.entered = self.light
        card.clicked = self.open
        self.tick()

    def light(self, key: str | None) -> None:
        for name, item in self.lit.items():
            self.card.canvas.itemconfig(item, state="normal" if name == key else "hidden")

    def open(self, key: str) -> None:
        tool = next(tool for tool in self.tools if tool.key == key)
        if tool.problem() is None:  # otherwise the row already says what is missing
            subprocess.Popen(tool.command, cwd=tool.folder)
        self.card.root.after(700, self.refresh)

    def refresh(self) -> None:
        titles = window_titles()
        states = {"clock": clock_status(titles, saved_clock()), "recorder": recorder_status(titles),
                  "voiceto": voiceto_status(marker_exists(VOICETO_MUTEX), *voiceto_key()),
                  "markit": markit_status(marker_exists(markit_mutex()))}  # fmt: skip
        for tool in self.tools:
            problem = tool.problem()
            text, active = (problem, False) if problem else states[tool.key]
            self.card.canvas.itemconfig(self.status[tool.key], text=text, fill=tool.colour if active else ui.DIM)

    def tick(self) -> None:
        if self.show_requested():
            self.card.bring_forward()
        self.refresh()
        self.card.root.after(1000, self.tick)

    def close(self) -> None:
        self.card.root.destroy()


def main() -> None:
    ui.sharp()
    show_requested = ui.single_instance("ProductivityToolsShow")
    if show_requested:
        Window(show_requested).card.root.mainloop()


if __name__ == "__main__":
    main()
