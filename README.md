# Smart Tour BD Desktop Application

Smart Tour BD (built on the SafeVoyage engine) is an offline Bangladesh tour &
travel booking desktop application built with Python Tkinter and SQLite.

## Requirements
- Python 3.10+ recommended
- Tkinter (normally included with standard Python on Windows)
- Third-party packages listed in `requirements.txt`: Pillow, reportlab, qrcode

## Run
```bash
python main.py
```

The first run automatically creates:
`database/safevoyage.db`

It then creates all required tables, indexes, and demo data before opening the login screen.
If you already have a `safevoyage.db` from an older version of the project, it is upgraded
in place the first time you run the new code - no data is lost.

## Demo logins
- admin / admin123
- customer / customer123
- vendor / vendor123

## Visual theme
The whole app follows a colourful, tourism-themed look and feel:
- A consistent palette (ocean teal, sunset orange, sky blue) and typography via `components/theme.py`.
- Every page has its own procedurally generated tourism banner (mountains, beaches, a bus on
  the road, a confirmed-ticket illustration, etc.) via `components/banners.py`. These are drawn
  with Pillow at runtime and cached under `generated/banners/`, so the app stays fully offline
  and doesn't depend on any downloaded or copyrighted photography.
- Reusable card/stat-tile/page-header widgets live in `components/widgets.py` so every screen
  stays visually consistent.

## Architecture
- `database/`: SQLite schema, migrations, connection layer, seed data
- `models/`: domain models can be added without coupling to GUI
- `views/`: Tkinter screens
- `services/`: business logic
- `components/`: theme, procedurally generated banners, and reusable GUI widgets
- `utils/`: shared helpers
- `generated/banners/`: cached tourism banner PNGs (regenerated automatically if deleted)
- `generated/tickets/`: generated ticket/receipt files
- `tests/`: automated tests

All SQL uses parameterized queries for user-supplied values. SQLite foreign keys are enabled on every connection.
