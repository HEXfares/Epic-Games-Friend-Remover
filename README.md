# Epic Games — Bulk Friend Remover

A simple Python script that removes all friends from your Epic Games account automatically.

---

## Requirements

- Python 3
- `requests` library

Install it with:
```
pip install requests
```

---

## Setup (do this once)

**1.** Run `setup.py`:
```
python setup.py
```

**2.** It'll give you a URL — open it in your browser while logged into your Epic account.

**3.** You'll see a page with an `authorizationCode` — copy it and paste it into the terminal.

**4.** A `device_auth.json` file will be created. Done.

---

## Usage

After setup, just run:
```
python epic.py
```

It'll show how many friends you have, ask you to confirm, then start removing them one by one.

---

## Notes

- The script handles rate limiting automatically — if Epic slows it down, it waits and resumes on its own.
- If the token expires mid-run, it refreshes it automatically too.
- Don't delete `device_auth.json` — you'll need to redo the setup if you do.
- `setup.py` only needs to be run once.
