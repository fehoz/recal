# recal
Flashcards that come back when you are about to forget them: recal shows one question at a time, asks whether you knew the answer, and schedules the card using five Leitner boxes.

## Before anything else, the idea

The Leitner method is old and simple. Every card lives in a numbered box. A card you answer correctly moves up one box and will not be shown again for a longer time. A card you miss goes straight back to box 1 and returns right away. Over a few weeks the cards you know drift into the high boxes and rarely trouble you, while the awkward ones keep coming back. recal implements exactly this and nothing fancier.

The waiting times, counted in days from the moment you answer:

| Box | Shown again after |
| --- | --- |
| 1 | immediately (same day) |
| 2 | 1 day |
| 3 | 3 days |
| 4 | 7 days |
| 5 | 14 days |

A correct answer in box 5 keeps the card in box 5 and sets the next review for two weeks ahead.

## Run it

Python 3.8 or newer, with tkinter. No other packages.

    python3 app.py

From a release file, use `python3 recal.pyz`.

## Study flow

1. The top line tells you how many cards are due and how many exist.
2. The question appears in large type. Think of the answer first.
3. Press **Space** to reveal the back.
4. Press **Y** if you knew it, **N** if you did not. The buttons for these are disabled until the answer is showing, so you cannot grade a card blind.
5. The next due card appears. When none are left the card area says "All done for today."

Due cards are presented lowest box first, which means the ones you struggle with come before the comfortable ones. The same card is not shown twice in a row unless it is the only one due.

The line of small counters under the card, such as `B1:4  B2:2  B3:0  B4:1  B5:7`, shows how many cards sit in each box. A healthy deck has most cards creeping rightward over time.

## Adding and fixing cards

- **Ctrl+N** asks for the front and then the back. Cancelling either prompt, or leaving one blank, adds nothing.
- **Ctrl+E** edits the card currently on screen, keeping its box and schedule.
- **Ctrl+D** deletes the current card after a yes/no question.

New cards start in box 1 and are due today.

## All the keys

Space (reveal), Y (got it), N (missed), Ctrl+N (add), Ctrl+E (edit), Ctrl+D (delete), Ctrl+Q (quit). Y and N do nothing until the answer has been revealed.

## Where the deck is kept

`~/.config/recal/deck.json` on Linux and macOS; `%APPDATA%\recal\deck.json` on Windows. Each card holds `front`, `back`, `box` and `due` (an ISO date such as `2026-12-17`). It is plain JSON, so you can bulk-create cards in a text editor while the app is closed. Boxes outside 1-5 are clamped, and a card with an unreadable due date is treated as due today.

Saving happens after every grade and every edit.

## Tips for making good cards

- One fact per card. "Capital of Peru" is a good card; "all the Andean capitals" is a list you will half-remember and mis-grade.
- Phrase the front as a question you could answer out loud, and keep the back short enough to compare with your own answer in a second.
- Be strict when grading. Pressing Y for "I sort of knew it" defeats the schedule, because the card leaves the box where it needed more practice.
- Add cards when you meet the material, not in a big batch afterwards. Short, frequent sessions beat a long weekly one.
- Fix confusing cards with Ctrl+E rather than letting them keep failing.

## How a few weeks look

Day 1 you add twenty cards; all start in box 1 and are due. You get fifteen right and five wrong. The fifteen move to box 2, and the five stay in box 1 and keep returning until you get them right. Day 2 the fifteen are due again. Days 3 and 4 are quiet apart from stragglers. Day 5 the ones that reached box 3 on day 2 come back. By the end of the second week most of the deck sits in boxes 4 and 5 and a session takes two or three minutes.


## Honest limitations

- Dates are calendar days from the computer's local clock. If you travel across time zones, or change the system date, cards may appear a day early or late.
- There is a single deck. Use separate folders and the `HOME`/`APPDATA` environment to run separate decks if you need them.
- Cards are text only: no images, audio, or formatting.
- There is no import from CSV or Anki, and no export either; the JSON is the export.
- There are no statistics beyond the box counts, and no streaks.
- Grading is binary. There is no "hard" or "easy" button.
- If you study through the whole backlog in one sitting, missed cards return immediately and may repeat several times in that session. That is intended.

## Questions

**A card I got right is back already.** It was in box 1, whose interval is zero days. Once it is promoted to box 2 it waits a day.

**Can I reset a card's progress?** Edit the `box` to 1 and `due` to today in the file, or delete and re-add the card.

**I added a card and it jumped to the front.** New cards land in box 1, which sorts first.

**What counts as "due"?** Any card whose due date is today or earlier.

**Will it nag me?** No. It only shows what you ask it to; there are no notifications.

## What I would like to add

- CSV import for bulk decks.
- Reverse mode, where the back is the question.
- A "hard" button that holds a card in its current box.
- Per-deck files chosen at launch.

## License

MIT, see LICENSE.
