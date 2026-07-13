
# Maths Quiz Game

A simple maths quiz game I built in Python that runs in the terminal.

I made this to practice Python and today I'm learning Git.

## What it does

- Pick a difficulty: easy, moderate, or hard
- Answer maths questions against the clock (10 seconds each)
- Build up a streak for a score multiplier (up to x3)
- Answer fast for a speed bonus
- Daily challenge mode (same questions for everyone each day, once per day)
- Saves your scores to a JSON file so they're still there next time
- View all your past scores
- Search past scores by date, score, or mode
- See stats (games played, best score, average) per mode
- Leaderboard per mode (top 5)
- Clear all your scores if you want to start fresh

## How to run it

```bash
python main.py
```

Then just follow the menu — type a number and press enter.

### Terminal quick play

**Choose any mode of your choice**
```bash
python main.py easy
```

Boom the game starts

## Project structure

- `main.py` – starting point of the program
- `cli.py` – the menu and game loop, handles user input
- `game.py` – the actual game logic (questions, scoring, streaks)
- `models.py` – the Score class, how a single score is stored
- `storage.py` – saving/loading scores to/from JSON
- `display.py` – all the printing/formatting for the terminal
- `config.py` – settings like number of questions per mode
- `exceptions.py` – custom errors (invalid mode, invalid answer)

## Settings

You can change these with a `.env` file:

```
NUM_EASY_QUESTIONS=5
NUM_MODERATE_QUESTIONS=10
NUM_HARD_QUESTIONS=20
DAILY_CHALLENGE_QUESTIONS=10
```

## Things I still want to add

- [ ] Better error handling
- [ ] Maybe a GUI version someday
- [ ] Unit tests

## Notes to self

Learning Git today — commit early, commit often. Don't be afraid to mess it up,
that's what version control is for.
