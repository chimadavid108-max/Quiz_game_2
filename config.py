import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "Maths Quiz Game"
VALID_MODES = ["easy", "moderate", "hard"]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
GAME_FILE = os.path.join(DATA_DIR, "math_game.json")

os.makedirs(DATA_DIR, exist_ok=True)

DIVIDER_WIDTH = int(os.getenv("DIVIDER_WIDTH", "48"))
NUM_EASY_QUESTIONS = int(os.getenv("NUM_EASY_QUESTIONS", "5"))
NUM_MODERATE_QUESTIONS = int(os.getenv("NUM_MODERATE_QUESTIONS", "10"))
NUM_HARD_QUESTIONS = int(os.getenv("NUM_HARD_QUESTIONS", "20"))
DAILY_QUESTIONS = int(os.getenv("DAILY_CHALLENGE_QUESTIONS", "10"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "WARNING")
