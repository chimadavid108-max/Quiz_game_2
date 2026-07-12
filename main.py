import sys
from config import APP_NAME, GAME_FILE, VALID_MODES
from ui.cli import play_mode, run

if __name__ == "__main__":
    if len(sys.argv) == 2:
        mode = sys.argv[1].lower()
        if mode not in VALID_MODES:
            sys.stderr.write(
                f"❌ Invalid mode '{mode}'. "
                f"Choose from: {', '.join(VALID_MODES)}\n"
            )
            sys.exit(1)
        play_mode(mode, GAME_FILE)
    elif len(sys.argv) == 1:
        run(APP_NAME, GAME_FILE)
    else:
        sys.stderr.write("Usage: python main.py [easy|moderate|hard]\n")
        sys.exit(1)
