#!/usr/bin/env python3
"""recal - a flashcard trainer using Leitner boxes."""
import datetime as dt
import json
import os
import sys
import tkinter as tk
from tkinter import messagebox, simpledialog

NAME = "recal"
BOXES = 5
INTERVAL_DAYS = {1: 0, 2: 1, 3: 3, 4: 7, 5: 14}  # days until a card in box N is due again


def config_dir():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def today():
    return dt.date.today()


def is_due(card):
    try:
        return dt.date.fromisoformat(card["due"]) <= today()
    except (ValueError, KeyError, TypeError):
        return True


class Recal:
    def __init__(self, root):
        self.root = root
        root.title("recal")
        root.geometry("560x420")
        root.minsize(460, 340)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.cards = self.load()
        self.current = None
        self.revealed = False

        self.info = tk.StringVar()
        tk.Label(root, textvariable=self.info, fg="#555").pack(pady=(10, 0))
        self.front = tk.Label(root, text="", font=("Helvetica", 20, "bold"), wraplength=500, justify="center")
        self.front.pack(pady=(18, 6), padx=20)
        self.back = tk.Label(root, text="", font=("Helvetica", 16), fg="#1a5fb4", wraplength=500, justify="center")
        self.back.pack(pady=6, padx=20)

        self.bar = tk.Frame(root)
        self.bar.pack(pady=10)
        self.show_btn = tk.Button(self.bar, text="Show answer (Space)", command=self.reveal)
        self.show_btn.grid(row=0, column=0, padx=4)
        self.right_btn = tk.Button(self.bar, text="Got it (Y)", command=lambda: self.grade(True))
        self.wrong_btn = tk.Button(self.bar, text="Missed (N)", command=lambda: self.grade(False))
        self.right_btn.grid(row=0, column=1, padx=4)
        self.wrong_btn.grid(row=0, column=2, padx=4)

        self.boxes = tk.Label(root, text="", fg="#666", font=("Courier", 11))
        self.boxes.pack(pady=4)
        foot = tk.Frame(root)
        foot.pack(side="bottom", pady=10)
        tk.Button(foot, text="Add card (Ctrl+N)", command=self.add_card).pack(side="left", padx=3)
        tk.Button(foot, text="Edit (Ctrl+E)", command=self.edit_card).pack(side="left", padx=3)
        tk.Button(foot, text="Delete (Ctrl+D)", command=self.delete_card).pack(side="left", padx=3)

        root.bind("<space>", lambda e: self.reveal())
        root.bind("<Key-y>", lambda e: self.grade(True))
        root.bind("<Key-n>", lambda e: self.grade(False))
        root.bind("<Control-n>", lambda e: self.add_card())
        root.bind("<Control-e>", lambda e: self.edit_card())
        root.bind("<Control-d>", lambda e: self.delete_card())
        root.bind("<Control-q>", lambda e: self.quit())
        self.next_card()

    def next_card(self):
        due = [c for c in self.cards if is_due(c)]
        due.sort(key=lambda c: (c["box"], c["front"].lower()))
        self.revealed = False
        self.back.config(text="")
        if self.current in due and len(due) > 1:
            due.remove(self.current)  # avoid repeating the card just shown
        self.current = due[0] if due else None
        if self.current is None:
            msg = "No cards yet. Press Ctrl+N to add one." if not self.cards else "All done for today."
            self.front.config(text=msg)
        else:
            self.front.config(text=self.current["front"])
        self.update_buttons()
        self.update_info(len(due))

    def update_buttons(self):
        have = self.current is not None
        self.show_btn.config(state="normal" if have and not self.revealed else "disabled")
        st = "normal" if have and self.revealed else "disabled"
        self.right_btn.config(state=st)
        self.wrong_btn.config(state=st)

    def update_info(self, due_count):
        self.info.set("%d due today, %d cards in total" % (due_count, len(self.cards)))
        counts = [sum(1 for c in self.cards if c["box"] == b) for b in range(1, BOXES + 1)]
        self.boxes.config(text="  ".join("B%d:%d" % (b, n) for b, n in enumerate(counts, 1)))

    def reveal(self):
        if self.current and not self.revealed:
            self.revealed = True
            self.back.config(text=self.current["back"])
            self.update_buttons()

    def grade(self, ok):
        if not self.current or not self.revealed:
            return
        c = self.current
        c["box"] = min(BOXES, c["box"] + 1) if ok else 1
        c["due"] = (today() + dt.timedelta(days=INTERVAL_DAYS[c["box"]])).isoformat()
        self.save()
        self.next_card()

    def ask_card(self, front="", back=""):
        f = simpledialog.askstring("recal", "Front (question):", initialvalue=front, parent=self.root)
        if f is None or not f.strip():
            return None
        b = simpledialog.askstring("recal", "Back (answer):", initialvalue=back, parent=self.root)
        if b is None or not b.strip():
            return None
        return f.strip(), b.strip()

    def add_card(self):
        res = self.ask_card()
        if res:
            self.cards.append({"front": res[0], "back": res[1], "box": 1, "due": today().isoformat()})
            self.save()
            self.current = None
            self.next_card()

    def edit_card(self):
        if not self.current:
            return
        res = self.ask_card(self.current["front"], self.current["back"])
        if res:
            self.current["front"], self.current["back"] = res
            self.save()
            self.front.config(text=res[0])
            if self.revealed:
                self.back.config(text=res[1])

    def delete_card(self):
        if self.current and messagebox.askyesno("recal", "Delete this card?"):
            self.cards.remove(self.current)
            self.current = None
            self.save()
            self.next_card()

    def path(self):
        return os.path.join(config_dir(), "deck.json")

    def load(self):
        try:
            with open(self.path(), "r", encoding="utf-8") as fh:
                data = json.load(fh)
            cards = []
            for c in data.get("cards", []):
                box = int(c.get("box", 1))
                cards.append({"front": str(c["front"]), "back": str(c["back"]),
                              "box": max(1, min(BOXES, box)), "due": str(c.get("due", today().isoformat()))})
            return cards
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return []

    def save(self):
        try:
            with open(self.path(), "w", encoding="utf-8") as fh:
                json.dump({"cards": self.cards}, fh, indent=2)
        except OSError:
            pass

    def quit(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    Recal(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
