"""The shared look of the desktop tools: a dark card with no Windows frame, amber accents,
smooth shapes.  Used by the Productivity Tools launcher (tools.py, beside this file) and by
RecordAll.  ProjectTrack was built first and still carries its own copy.

Sizes are for a 100% display; `k` is the display scale (2.0 on a 200% screen).  Shapes are
drawn with Pillow three times too large and shrunk, which is what makes the curves smooth;
words and symbols are drawn on top by tkinter.
"""

from __future__ import annotations

import ctypes
import math
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageTk

CARD, DISC, RAISED, UNLIT, EDGE = "#101216", "#161A20", "#1D222A", "#272B34", "#343A45"
ACCENT, BLUE, RED, TEXT, DIM = "#FFA630", "#7CC4FF", "#FF5A4F", "#ECE8E1", "#6B7280"
GREEN = "#6FD9A6"
SYMBOLS = "Segoe MDL2 Assets"  # Windows' own icon font

SUPERSAMPLE = 3


def saved_files(*parts: str) -> Path:
    """Where the tools keep what they save for you: the "Productivity Tools" folder in
    Documents (wherever Windows has put Documents), not the folders the programs are in.
    So saved_files("Meetings") is Documents\\Productivity Tools\\Meetings."""
    documents = ctypes.create_unicode_buffer(260)
    ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, documents)  # 5: the Documents folder
    return Path(documents.value, "Productivity Tools", *parts)


def sharp() -> None:
    """Call before the window is made: sharp, not stretched, on a scaled display."""
    ctypes.windll.shcore.SetProcessDpiAwareness(1)


def spaced(text: str) -> str:
    return " ".join(text)  # wide letter spacing for the small labels


def paint(k: float, width: float, height: float, painter, background: str | None = None) -> Image.Image:
    """A picture `width` by `height`.  `painter(draw, s)` draws it; multiply every size by `s`.
    Without a background the picture is see-through where nothing was drawn."""
    s = k * SUPERSAMPLE
    image = Image.new("RGBA", (round(width * s), round(height * s)), background or (0, 0, 0, 0))
    painter(ImageDraw.Draw(image), s)
    return image.resize((round(width * k), round(height * k)), Image.LANCZOS)


def circle(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, **style) -> None:
    draw.ellipse([x - r, y - r, x + r, y + r], **style)


def arc_segment(draw, x: float, y: float, r: float, w: float, start: float, end: float, colour: str,
                gap: float = 4) -> None:  # fmt: skip
    """A piece of a ring from `start` to `end` degrees (0 = three o'clock, clockwise), with
    rounded ends, leaving half of `gap` degrees clear at each end."""
    inset = gap / 2 + math.degrees(w / 2 / r)  # the round ends take up some of the gap
    start, end = start + inset, end - inset
    outer = r + w / 2
    draw.arc([x - outer, y - outer, x + outer, y + outer], start, end, fill=colour, width=round(w))
    for angle in (math.radians(start), math.radians(end)):
        circle(draw, x + r * math.cos(angle), y + r * math.sin(angle), w / 2, fill=colour)


def with_glow(image: Image.Image, colour: str, radius: float, strength: float = 0.5) -> Image.Image:
    """The picture with a soft light of `colour` around whatever is drawn in it."""
    halo = Image.new("RGBA", image.size, colour)
    halo.putalpha(image.getchannel("A").filter(ImageFilter.GaussianBlur(radius)).point(lambda v: v * strength))
    return Image.alpha_composite(halo, image)


def single_instance(name: str):
    """None when this program is already open (the open one is asked to come forward).
    Otherwise a function that says whether a later start has asked for the window."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateEventW.restype = ctypes.c_void_p
    kernel32.CreateEventW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_wchar_p]
    kernel32.SetEvent.argtypes = [ctypes.c_void_p]
    kernel32.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    event = kernel32.CreateEventW(None, False, False, name)
    if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        kernel32.SetEvent(event)
        return None
    return lambda: kernel32.WaitForSingleObject(event, 0) == 0


class Card:
    """A frameless dark window with one canvas.  Drag it anywhere; the top right has a
    minimise button and, unless `close_button` is off, a close button.

    Name the clickable places in `areas` (name -> test(x, y), in 100% sizes) and set `clicked`
    to be told which was pressed; `entered` is told when the mouse moves onto another (or None).
    """

    def __init__(self, width: int, height: int, *, on_close, close_button: bool = True, on_top: bool = False,
                 position: tuple | None = None, top_right: bool = False) -> None:  # fmt: skip
        self.width, self.height, self.on_close, self.close_button = width, height, on_close, close_button
        self.areas: dict[str, object] = {}
        self.clicked = self.entered = lambda _name: None
        self.moved = lambda: None  # called after a drag; `position` is then up to date
        self.over: str | None = None
        self.drag: tuple[int, int] | None = None
        self.images: list = []  # tkinter drops a picture nothing else refers to

        self.root = root = tk.Tk()
        self.k = k = root.winfo_fpixels("1i") / 96
        root.overrideredirect(True)  # no Windows frame
        root.protocol("WM_DELETE_WINDOW", on_close)  # "Close window" on the taskbar button
        root.configure(bg=CARD)
        root.attributes("-topmost", on_top)
        w, h = round(width * k), round(height * k)
        root.geometry(f"{w}x{h}")
        self.place(position, w, h, top_right)
        self.canvas = canvas = tk.Canvas(root, width=w, height=h, highlightthickness=0, bg=CARD)
        canvas.pack()
        canvas.bind("<Button-1>", self.press)
        canvas.bind("<B1-Motion>", self.pull)
        canvas.bind("<ButtonRelease-1>", self.release)
        canvas.bind("<Motion>", self.hover)
        canvas.bind("<Leave>", lambda _event: self.set_over(None))
        self.frameless_extras()

    # -- putting things on the card ------------------------------------------------------------

    def image(self, image: Image.Image, *, at: tuple[float, float] = (0, 0), crop: bool = False, **options) -> int:
        """Add a picture with its top left corner at `at`.  `crop` keeps only the part of a
        card-sized picture with something in it, which is much faster to show and hide."""
        x, y = round(at[0] * self.k), round(at[1] * self.k)
        if crop and (box := image.getbbox()):
            image, x, y = image.crop(box), x + box[0], y + box[1]
        photo = ImageTk.PhotoImage(image)
        self.images.append(photo)
        return self.canvas.create_image(x, y, anchor="nw", image=photo, **options)

    def text(self, x: float, y: float, family: str, px: float, colour: str, **options) -> int:
        return self.canvas.create_text(x * self.k, y * self.k, font=(family, -round(px * self.k)), fill=colour,
                                       **options)  # fmt: skip

    def header(self, title: str) -> None:
        self.text(18, 21, "Bahnschrift Light", 10, DIM, text=spaced(title.upper()), anchor="w")
        if self.close_button:
            self.text(self.width - 21, 21, SYMBOLS, 9, DIM, text="")
        self.text(self.width - (47 if self.close_button else 21), 21, SYMBOLS, 9, DIM, text="")  # minimise

    def icon(self, image: Image.Image) -> None:
        photo = ImageTk.PhotoImage(image)
        self.images.append(photo)
        self.root.iconphoto(True, photo)

    # -- the window itself ---------------------------------------------------------------------

    def place(self, position, w: int, h: int, top_right: bool) -> None:
        """At position; without one, top right or the middle of the screen.  Always on a screen."""
        metric = ctypes.windll.user32.GetSystemMetrics
        left, top, across, down = metric(76), metric(77), metric(78), metric(79)  # all the screens together
        try:
            x, y = int(position[0]), int(position[1])
        except (TypeError, ValueError, IndexError):
            across_main, down_main, margin = self.root.winfo_screenwidth(), self.root.winfo_screenheight(), round(40 * self.k)
            x = across_main - w - margin if top_right else (across_main - w) // 2
            y = 2 * margin if top_right else (down_main - h) // 2
        self.position = (min(max(x, left), left + across - w), min(max(y, top), top + down - h))
        self.root.geometry(f"+{self.position[0]}+{self.position[1]}")

    def frameless_extras(self) -> None:
        """A frameless window has no taskbar button, cannot be minimised and has square
        corners; give all three back."""
        self.root.update_idletasks()
        user32, dwm = ctypes.windll.user32, ctypes.windll.dwmapi
        user32.GetParent.restype = ctypes.c_void_p
        user32.GetParent.argtypes = [ctypes.c_void_p]
        user32.GetWindowLongW.argtypes = [ctypes.c_void_p, ctypes.c_int]
        user32.SetWindowLongW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_long]
        user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
        dwm.DwmSetWindowAttribute.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32]
        self.handle = handle = user32.GetParent(self.root.winfo_id())
        style = user32.GetWindowLongW(handle, -20)  # extended style
        user32.SetWindowLongW(handle, -20, (style & ~0x80) | 0x40000)  # not a tool window; an app window
        style = user32.GetWindowLongW(handle, -16)
        user32.SetWindowLongW(handle, -16, style | 0x20000)  # may be minimised (also by its taskbar button)
        dwm.DwmSetWindowAttribute(handle, 33, ctypes.byref(ctypes.c_int(2)), 4)  # rounded corners (Windows 11)
        self.root.withdraw()  # the taskbar only notices the new style when the window is shown again
        self.root.after(10, self.root.deiconify)

    def minimise(self) -> None:
        ctypes.windll.user32.ShowWindow(self.handle, 6)  # tkinter cannot minimise a frameless window itself

    def bring_forward(self) -> None:
        on_top = bool(self.root.attributes("-topmost"))
        ctypes.windll.user32.ShowWindow(self.handle, 9)  # restore if minimised
        self.root.deiconify()
        self.root.attributes("-topmost", True)
        self.root.attributes("-topmost", on_top)
        self.root.focus_force()

    # -- mouse ---------------------------------------------------------------------------------

    def hit(self, event) -> str | None:
        x, y = event.x / self.k, event.y / self.k
        if y < 38 and x > self.width - 34:
            return "close" if self.close_button else "minimise"
        if y < 38 and x > self.width - 60 and self.close_button:
            return "minimise"
        return next((name for name, inside in self.areas.items() if inside(x, y)), None)

    def set_over(self, name: str | None) -> None:
        if name != self.over:
            self.over = name
            self.canvas.config(cursor="hand2" if name else "")
            self.entered(name)

    def hover(self, event) -> None:
        self.set_over(self.hit(event))

    def press(self, event) -> None:
        name = self.hit(event)
        if name == "close":
            self.on_close()
        elif name == "minimise":
            self.minimise()
        elif name:
            self.clicked(name)
        else:
            self.drag = (event.x, event.y)

    def pull(self, event) -> None:
        if self.drag:
            self.root.geometry(f"+{event.x_root - self.drag[0]}+{event.y_root - self.drag[1]}")

    def release(self, _event) -> None:
        if self.drag:
            self.drag = None
            self.position = (self.root.winfo_x(), self.root.winfo_y())
            self.moved()
