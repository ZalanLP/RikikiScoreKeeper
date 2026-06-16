# Riki Scorekeeper - GUI Version

## How to Run

### On Windows:
1. Open PowerShell or Command Prompt
2. Navigate to the project folder:
   ```powershell
   cd "c:\Users\zalan\Documents\Projects"
   ```
3. Run the app with Python:
   ```powershell
   python Riki.py
   ```

### If Python isn't recognized:
Try one of these commands:
```powershell
python3 Riki.py
py Riki.py
```

## Features

✓ **Setup Screen**: Configure game settings before playing
  - Set number of players (2-6)
  - Enter custom player names
  - Choose to track by rounds or target score
  - Enable/disable special rules

✓ **Game Tracking**: Easy-to-use GUI for recording rounds
  - Visual scoreboard showing all player scores
  - Input forms for bets and tricks
  - Automatic validation of round data
  - Support for double one-card rounds

✓ **Game Rules**:
  - Correct bet = 10 + bet amount points
  - Incorrect bet = -(absolute difference) points
  - Optional no-trump rule enforcement
  - Optional double one-card round mode

✓ **Game Over Screen**: Shows final scores and winner(s)

## Requirements

- Python 3.6+ (tkinter comes built-in with Python)
- No additional packages needed!

## Troubleshooting

**"No module named 'tkinter'"**: Tkinter comes with Python, but on some Linux systems you need to install it separately:
```bash
sudo apt-get install python3-tk  # Ubuntu/Debian
```

**Window is too small**: You can resize the window by dragging the edges.
