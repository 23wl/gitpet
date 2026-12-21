import os
import queue
import random
import threading
import time
import tkinter as tk

from .state import load_state, save_state
from .daemon import check_repo
from .pets import unlocked_hats, unlocked_beds

TRANSPARENT = "#010203"

PETS = {
    "dog": {
        "color": "#D2A679",
        "poses": {
            "normal": [
                "        /\\_/\\",
                "       ( o.o )",
                "        > ^ <",
                "       /|   |\\",
                "      (_|   |_)",
            ],
            "blink": [
                "        /\\_/\\",
                "       ( -.- )",
                "        > ^ <",
                "       /|   |\\",
                "      (_|   |_)",
            ],
            "happy": [
                "        /\\_/\\",
                "       ( ^.^ )",
                "        > ^ <",
                "       /|   |\\",
                "      (_|   |_)",
            ],
        },
    },
    "cat": {
        "color": "#FFB347",
        "poses": {
            "normal": [
                "      /\\_/\\",
                "     ( o.o )",
                "      > ^ <",
                "     /     \\",
                "    /       \\",
            ],
            "blink": [
                "      /\\_/\\",
                "     ( -.- )",
                "      > ^ <",
                "     /     \\",
                "    /       \\",
            ],
            "happy": [
                "      /\\_/\\",
                "     ( ^.^ )",
                "      > ^ <",
                "     /     \\",
                "    /       \\",
            ],
        },
    },
    "lizard": {
        "color": "#7EC850",
        "poses": {
            "normal": [
                "      ______",
                "     / o  o \\",
                "    |   --   |",
                "     \\______/",
                "      |    |",
                "      |    |",
            ],
            "blink": [
                "      ______",
                "     / -  - \\",
                "    |   --   |",
                "     \\______/",
                "      |    |",
                "      |    |",
            ],
            "happy": [
                "      ______",
                "     / ^  ^ \\",
                "    |   --   |",
                "     \\______/",
                "      |    |",
                "      |    |",
            ],
        },
    },
}

HAT_LINES = {
    "none": "",
    "beanie": "      (###)      ",
    "tophat": "      [===]\n      |   |      ",
    "crown": "      \\^^^/      ",
}

BED_LINES = {
    "none": "",
    "cardboard": "    [________]    ",
    "cushion": "    (~~~~~~~~)    ",
    "throne": "    [========]    ",
}

EMOTES = ["\u2665 \u2665", "zzz", "\u2728 \u2728", "\U0001F338", "\U0001F4AB"]


class Overlay:
    def __init__(self):
        self.state = load_state()
        self.q = queue.Queue()
        self.pose = "normal"
        self.pose_until = 0
        self.emote = ""
        self.emote_until = 0
        self.next_emote = time.time() + random.randint(40, 90)
        self.next_blink = time.time() + random.uniform(3, 6)
        self._terminal_active = False

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-transparentcolor", TRANSPARENT)
        self.root.configure(bg=TRANSPARENT)
        w, h = 260, 230
        sw = self.root.winfo_screenwidth()
        self.root.geometry(f"{w}x{h}+{sw - w - 20}+20")
        self.root.attributes("-topmost", True)

        self.text = tk.Text(
            self.root, bg=TRANSPARENT, bd=0, highlightthickness=0,
            font=("Consolas", 10), fg="white", wrap="none",
        )
        self.text.pack(fill="both", expand=True)
        self.text.tag_configure("pet", foreground=self._pet_color())
        self.text.tag_configure("hat", foreground="#FFFFFF")
        self.text.tag_configure("bed", foreground="#A0A0A0")
        self.text.tag_configure("name", foreground="#FFFF99")
        self.text.tag_configure("emote", foreground="#FF69B4")

        self.root.after(100, self._tick)
        t = threading.Thread(target=self._watcher, daemon=True)
        t.start()

    def _pet_color(self):
        return PETS.get(self.state["pet"], PETS["dog"])["color"]

    def _build(self):
        pet = PETS.get(self.state["pet"], PETS["dog"])
        pose = self.pose if self.pose in pet["poses"] else "normal"
        lines = []
        # hat
        hat = self.state["equipped"].get("hat", "none")
        hat_art = HAT_LINES.get(hat, "")
        if hat_art:
            for hl in hat_art.split("\n"):
                lines.append(("hat", hl))
        # pet pose
        for pl in pet["poses"][pose]:
            lines.append(("pet", pl))
        # bed
        bed = self.state["equipped"].get("bed", "none")
        bed_art = BED_LINES.get(bed, "")
        if bed_art:
            lines.append(("bed", bed_art))
        # name
        lines.append(("name", f"  {self.state.get('name','pet')}  ({self.state.get('commits',0)} commits)"))
        # emote
        if self.emote and time.time() < self.emote_until:
            lines.append(("emote", f"      {self.emote}"))
        return lines

    def _render(self):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        for tag, line in self._build():
            self.text.insert("end", line + "\n", tag)
        self.text.configure(state="disabled")

    def _set_pose(self, pose, seconds=4):
        self.pose = pose
        self.pose_until = time.time() + seconds

    def _set_emote(self, emote, seconds=3):
        self.emote = emote
        self.emote_until = time.time() + seconds

    def _update_zorder(self):
        if os.name != "nt":
            return
        try:
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.windll.user32
            hwnd = user32.GetForegroundWindow()
            buf = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, buf, 256)
            title = buf.value.lower()
            terms = ("terminal", "command prompt", "powershell", "git bash", "cmd.exe", "console")
            is_term = any(t in title for t in terms)
            if is_term != self._terminal_active:
                self._terminal_active = is_term
                if is_term:
                    self.root.attributes("-topmost", False)
                    self.root.lower()
                else:
                    self.root.attributes("-topmost", True)
        except Exception:
            pass

    def _tick(self):
        self._update_zorder()
        now = time.time()
        # revert pose
        if self.pose != "normal" and now >= self.pose_until:
            self.pose = "normal"
        # blink
        if now >= self.next_blink:
            if self.pose == "normal":
                self._set_pose("blink", 0.4)
            self.next_blink = now + random.uniform(4, 8)
        # random emote
        if now >= self.next_emote:
            self._set_emote(random.choice(EMOTES), 3)
            self.next_emote = now + random.randint(50, 110)
        # process queue
        try:
            while True:
                msg = self.q.get_nowait()
                if msg == "commit":
                    self._set_pose("happy", 5)
                    self._set_emote("\U0001F389 new commit!", 4)
                elif msg == "reload":
                    self.state = load_state()
        except queue.Empty:
            pass
        self._render()
        self.root.after(500, self._tick)

    def _watcher(self):
        while True:
            state = load_state()
            repos = state.get("repos", [])
            changed = False
            for repo in repos:
                if os.path.isdir(repo):
                    n = check_repo(repo, state)
                    if n:
                        changed = True
                        self.q.put("commit")
            if changed:
                save_state(state)
                self.q.put("reload")
            time.sleep(20)

    def run(self):
        self.root.mainloop()


def run_overlay():
    Overlay().run()
