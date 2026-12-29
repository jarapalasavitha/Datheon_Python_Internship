# Datheon Python Internship

Python projects built during the **Datheon AI Systems & Automation Studio** internship.

| Task | Project | File |
|------|---------|------|
| 1 | Hangman Word Guessing Game | `hangman.py` |
| 2 | Stock Portfolio Performance Tracker | `portfolio.py` |
| 3 | Automated File Organizer & Cleanup Utility | `organizer.py` |
| 4 | Rule-Based Interactive Terminal Chatbot | `chatbot.py` |

**Requirements:** Python 3 (the standard library is enough; `yfinance` is optional for Task 2).

---

## Task 1: Hangman Word Guessing Game (Console)

A terminal game where the player guesses a hidden word letter by letter within 6 attempts.

**Features**
- Random word selection with `random.choice()`
- Masked word display (e.g. `_ A _ H E O N`)
- ASCII gallows art that updates after each wrong guess
- Tracks guessed letters, with no penalty for repeats
- Input validation, win/game-over screens, play-again option
- Loads `words.txt` if present, otherwise uses a built-in list

**Run:** `python hangman.py`

---

## Task 2: Stock Portfolio Performance Tracker

Tracks an investment portfolio and logs the results to CSV.

**Features**
- Enter ticker, buy price and quantity (stored in a dictionary)
- Fetches the current price (live via `yfinance`, otherwise sample prices or manual entry)
- Calculates invested amount, current value, and gain/loss with % per holding
- Shows total portfolio value in a formatted table
- Saves a timestamped summary to `portfolio_summary.csv`

**Run:** `python portfolio.py`

---

## Task 3: Automated File Organizer & Cleanup Utility

Sorts a cluttered folder (e.g. Downloads) into category subfolders.

**Features**
- Checks each file's extension and creates folders: Documents, Images, Videos, Archives, Code, Others
- Moves files safely with `shutil.move()`
- Handles naming collisions (`file (1).pdf`) so nothing is overwritten
- Catches `PermissionError`, `FileExistsError` and other errors with try-except
- Dry-run preview mode
- Prints a summary and writes `organizer.log`

**Run:** `python organizer.py`

---

## Task 4: Rule-Based Interactive Terminal Chatbot

A customer-support style assistant built with keywords and regular expressions.

**Features**
- Regex intent matching: hours, prices, products, location, contact, refunds, shipping, payment
- Multi-intent replies (one message can trigger several answers)
- Optional JSON FAQ dataset (`faq.json`)
- Conversation states: greeting, intent, resolution, exit
- Fallback replies for unknown queries
- Exit with `bye`, `exit` or `quit`

**Run:** `python chatbot.py`

---

## Concepts Used
String manipulation, loops, conditionals, functions, dictionaries and sets, file handling, CSV/JSON, regular expressions, `os`/`shutil`/`pathlib`, exception handling, logging.

## Author
JARAPALA SAVITHA BAI
