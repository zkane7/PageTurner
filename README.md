# PageTurner

A Windows sheet music PDF viewer with MIDI foot pedal page turning.

PageTurner is designed for musicians who want a reliable hands-free way to navigate digital sheet music during rehearsal or performance. It displays two PDF pages at a time and supports MIDI controller mapping with pedal debouncing to prevent accidental multiple page turns.

---

# Features

## PDF Sheet Music Viewer

- Opens PDF sheet music files
- Displays two pages side-by-side
- Uses high-resolution PDF rendering
- Uses page caching for fast page turns
- Fullscreen support
- Keyboard navigation:
  - Left arrow: previous page spread
  - Right arrow: next page spread
  - F11: fullscreen

## MIDI Foot Pedal Support

- Supports MIDI Control Change messages
- MIDI Learn automatically detects pedal controls
- Stores MIDI mappings between sessions
- Configurable MIDI channel and controller number
- Debouncing prevents accidental multiple page turns

Example behavior:

```
Soft pedal press:

CC 67 value 127
        |
        v
    Page turns once


Pedal held:

CC 67 value 127
CC 67 value 127
CC 67 value 127

        |
        v

    Ignored


Pedal release:

CC 67 value 0

        |
        v

    System re-arms
```

---

# Installation

## Requirements

- Windows 10/11
- Python 3.12+
- Git
- Optional MIDI controller or pedal

---

# Install Python

Download Python:

https://www.python.org/downloads/windows/

During installation enable:

```
Add Python to PATH
```

Verify:

```bash
py --version
```

---

# Install uv

PageTurner uses `uv` for Python environment management.

Install:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify:

```bash
uv --version
```

---

# Clone the Repository

Using SSH:

```bash
git clone git@github.com:<username>/PageTurner.git
```

Enter the directory:

```bash
cd PageTurner
```

---

# Create Python Environment

Create the virtual environment:

```bash
uv venv --python 3.12
```

Activate:

Git Bash:

```bash
source .venv/Scripts/activate
```

---

# Install Dependencies

```bash
uv pip install -r requirements.txt
```

---

# Running PageTurner

Start the application:

```bash
uv run python main.py
```

---

# MIDI Setup

## Connect MIDI Device

Connect your MIDI keyboard, controller, or pedal before starting PageTurner.

To list available MIDI devices:

```python
from midi import MIDIManager
from settings import Settings

midi = MIDIManager(Settings())

print(midi.list_devices())
```

---

## MIDI Learn

1. Open PageTurner
2. Click:

```
Learn MIDI
```

3. Press the pedal or MIDI button you want to use
4. The controller mapping will be saved automatically

Example:

```json
{
    "enabled": true,
    "type": "control_change",
    "channel": 0,
    "controller": 67,
    "threshold": 64,
    "debounce_ms": 300
}
```

---

# Configuration

Settings are stored in:

```
settings.json
```

Example:

```json
{
    "last_pdf": "",
    "last_page": 0,

    "viewer": {
        "zoom": 3.0,
        "cache_pages": 10
    },

    "midi": {
        "enabled": true,
        "type": "control_change",
        "channel": 0,
        "controller": 67,
        "threshold": 64,
        "debounce_ms": 300
    }
}
```

---

# Design Overview

PageTurner is designed as several independent modules.

```
                 main.py
                    |
                    v

              MainWindow
                    |
        +-----------+-----------+
        |                       |
        v                       v

    PDFViewer              MIDIManager
        |                       |
        v                       v

   PageCache              MIDI Thread
        |
        v

    PyMuPDF
        |
        v

      PDF Pages
```

---

# Components

## main.py

Application entry point.

Responsibilities:

- Creates Qt application
- Initializes logging
- Starts the main window

---

## mainwindow.py

Main application interface.

Responsibilities:

- Toolbar controls
- PDF loading
- Fullscreen control
- MIDI Learn button
- Connects MIDI events to page turns

---

## viewer.py

PDF rendering and display system.

Responsibilities:

- Displays two-page spreads
- Handles page navigation
- Displays rendered pages
- Uses the page cache

---

## cache.py

PDF rendering cache.

Responsibilities:

- Stores rendered page images
- Keeps nearby pages available
- Makes page turns fast

Example:

```
Current pages:

10 | 11


Cached:

7 8 9 10 11 12 13 14
```

---

## midi.py

MIDI input system.

Responsibilities:

- Detect MIDI devices
- Listen for MIDI messages
- Support MIDI Learn
- Filter unwanted repeated messages
- Implement pedal debounce

---

## settings.py

Persistent configuration.

Responsibilities:

- Save user preferences
- Store MIDI mappings
- Store viewer settings

---

# MIDI Page Turn Logic

The page turn system uses a press/release latch.

```
Pedal Press
     |
     v
Check debounce timer
     |
     v
Emit page_turn()
     |
     v
Wait for release


Pedal Release
     |
     v
System armed again
```

This prevents a held pedal from rapidly advancing through pages.

---

# Development Workflow

The main branch is protected.

Development workflow:

```
main
 |
 |
 +-- feature branch
          |
          |
          v
       Pull Request
          |
          v
        Merge
```

Example:

```bash
git checkout -b new-feature

git add .

git commit -m "Add feature"

git push -u origin new-feature
```

Then create a Pull Request.

---

# Future Improvements

Planned features:

- MIDI device selection UI
- Background PDF rendering
- Single-page performance mode
- Zoom controls
- Improved high-DPI scaling
- Restore last opened score
- Windows executable packaging
- Multiple MIDI actions
- Annotation support

---

# License

To be determined.