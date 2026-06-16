# Riki Scorekeeper - GUI Version

## Overview

Riki is a standalone Tkinter GUI scorekeeper for the card game Riki (Rikiki). It supports up to 12 players, round-based or target-score games, and automatic dealer rotation.

## How to Run

### On Windows:
1. Open PowerShell or Command Prompt
2. Navigate to the project folder:
   ```powershell
   cd "<path-to-cloned-repository>"
   ```
3. Run the app with Python:
   ```powershell
   python Riki.py
   ```

### On macOS or Linux:
1. Open a terminal
2. Navigate to the project folder:
   ```bash
   cd "<path-to-cloned-repository>"
   ```
3. Run the app with Python:
   ```bash
   python3 Riki.py
   ```

### If Python isn't recognized:
Try one of these commands:
```powershell
python3 Riki.py
py Riki.py
```

## Features

✓ **Player setup**
  - Supports 2 to 12 players
  - Scrollable player name entry list
  - Custom player names

✓ **Game length options**
  - Track by rounds or by target score
  - Configurable round count or target score value

✓ **Round progression**
  - Two-stage round entry: bet entry first, then trick entry
  - Dealer auto-rotation after each round
  - Optional dealer bet restriction enforcement

✓ **Card count progression for rounds mode**
  - Automatically ascends from 1 card up to max cards
  - Then descends from max cards back to 1 card
  - Supports optional two one-card rounds at the start/end of the cycle

✓ **Scoring rules**
  - Exact bet: +10 points plus 2×bet
  - Incorrect bet: -2 points per difference from actual tricks
  - Validates total bets and total tricks each round

✓ **Persistent scoreboard**
  - Two-column UI with controls on the left and live scores on the right
  - Final game screen shows sorted final scores and winner(s)
  - Confetti celebration shown when the game ends

## Rules and Validation

- Total bets cannot equal the number of cards in that round when dealer restriction is enabled
- Total tricks entered must equal the number of cards dealt for the round
- If the game is tracked by rounds, it ends automatically after the ascending and descending card cycle completes
- If the game is tracked by score, it ends when a player reaches the target score

## Requirements

- Python 3.6+ (tkinter is included with standard Python installations)
- No external dependencies

## Troubleshooting

**"No module named 'tkinter'"**: On some systems, tkinter may need to be installed separately:
```bash
sudo apt-get install python3-tk  # Ubuntu/Debian
```

**App window layout**: Resize the window if needed; the UI is designed to adjust inside the main window.
