import random
import functools
from datetime import date
from exceptions import InvalidModeError
from core.models import Score
from core.storage import load_data, save_data
from config import (
    GAME_FILE,
    VALID_MODES,
    NUM_EASY_QUESTIONS,
    NUM_MODERATE_QUESTIONS,
    NUM_HARD_QUESTIONS,
    DAILY_QUESTIONS,
)

# Used in question generator for cleaner logic
OPERATIONS = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b
}

POINTS_LEN = {
    "easy"    : (5, NUM_EASY_QUESTIONS),
    "moderate": (20, NUM_MODERATE_QUESTIONS),
    "hard"    : (50, NUM_HARD_QUESTIONS),
    "daily"   : (20, DAILY_QUESTIONS)
}


def validate_mode(func):
    @functools.wraps(func)
    def wrapper(self, mode, *args, **kwargs):
        mode = mode.lower()
        if mode not in VALID_MODES:
            raise InvalidModeError(f"Invalid mode '{mode}'")
        return func(self, mode, *args, **kwargs)
    return wrapper


class Game:
    def __init__(self):
        self.__scores = {}
        self.serial_num = 1
        self.__last_daily_date = None

    # ───── Utils and Helpers─────────────────────

    @staticmethod
    def format_duration(seconds):
        if seconds < 60:
            return f"{seconds}s"
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes}m {secs}s"

    @staticmethod
    def accuracy_label(correct, total):
        if total == 0:
            return "No questions"
        pct = (correct / total) * 100
        if pct == 100:
            return "Perfect! 💯"
        elif pct >= 80:
            return "Great! 🌟"
        elif pct >= 60:
            return "Good 👍"
        else:
            return "Keep practising 💪"

    @staticmethod
    def is_valid_mode(mode):
        return mode.lower() in VALID_MODES

    def is_perfect(self, correct, total):
        return correct == total
    
    # ────── Game function methods ────────────────

    def question_generator(self, r1, r2, num_questions):
        """Generate questions using the four basic operators randomly, with answers stored in dictionary. E.g {'12 + 4': 16}"""
        operators = ["+", "-", "*", "/"]
        seen = set()
        questions_index = 0

        while questions_index < num_questions:
            num2 = random.randint(r1, r2)
            op = random.choice(operators)

            if op == "/":
                answer = random.randint(1, 10)
                num1 = num2 * answer
                q = f"{num1} {op} {num2}"
                if q not in seen:
                    yield q, answer

            else:
                num1 = random.randint(r1, r2)
                if num1 <= num2:
                    num1, num2 = num2, num1

                q = f"{num1} {op} {num2}"
                if q not in seen:
                    yield q, OPERATIONS[op](num1, num2)
            seen.add(q)
            questions_index += 1


    @validate_mode
    def generate_questions(self, mode):
        if mode == "easy":
            num_questions = NUM_EASY_QUESTIONS
            r1, r2  = 1, 20
        elif mode == "moderate":
            num_questions = NUM_MODERATE_QUESTIONS
            r1, r2  = 10, 50
        elif mode == "hard":
            num_questions = NUM_HARD_QUESTIONS
            r1, r2 = 50, 500
        else:
            num_questions = 0
            r1, r2 = 0, 0

        return self.question_generator(r1, r2, num_questions)

    def generate_daily_questions(self, num_questions=DAILY_QUESTIONS, r1=10, r2=50):
        seed = self.get_daily_seed()
        random.seed(seed)
        questions = self.question_generator(r1, r2, num_questions)
        random.seed()
        return questions

    @validate_mode
    def add_score(self, mode, score):
        obj = Score(mode, score)
        s = self.serial_num
        self.serial_num += 1
        self.__scores[s] = obj
        return obj

    def all_scores(self):
        return sorted(
            self.__scores.values(),
            key=lambda x: x.get_date(),
            reverse=False
        )

    def search(self, predicate):
        return [s for s in self.__scores.values() if predicate(s)]

    def stats(self):
        result = {}
        for m in VALID_MODES:
            mode_scores = [s.score for s in self.__scores.values() if s.mode == m]
            result[m] = {
                "games": len(mode_scores),
                "total": sum(mode_scores),
                "best": max(mode_scores) if mode_scores else 0,
                "average": (
                    round(sum(mode_scores) / len(mode_scores), 1) if mode_scores else 0
                ),
            }
        return result

    def clear_scores(self):
        self.__scores.clear()
        self.serial_num = 0

    def has_played_today(self):
        today = date.today().isoformat()
        return self.__last_daily_date == today

    def mark_daily_played(self):
        self.__last_daily_date = date.today().isoformat()

    @validate_mode
    def leaderboard(self, mode, top_n=10):
        mode_scores = [
            s for s in self.__scores.values() if s.mode.lower() == mode.lower()
        ]
        ranked = sorted(mode_scores, key=lambda s: s.score, reverse=True)
        return ranked[:top_n]

    def get_daily_seed(self):
        today = date.today().isoformat()
        return today

    # ────── Persistence methods ——————────────────

    def save_game(self, filepath):
        data = {
            "scores": [s.to_dict() for s in self.__scores.values()],
            "last_daily_date": self.__last_daily_date,
        }
        save_data(filepath, data)

    def load_game(self, filepath):
        data = load_data(filepath)
        for i, s in enumerate(data.get("scores", []), 1):
            self.__scores[i] = Score.from_dict(s)
        self.serial_num = len(self.__scores)
        self.__last_daily_date = data.get("last_daily_date", None)

    @classmethod
    def from_dict(cls, data):
        game = cls()
        for i, s in enumerate(data.get("scores", {}, 1)):
            game.__scores[i] = s
        game.serial_num = len(game.__scores)
        game.__last_daily_date = data.get("last_daily_date", None)
        return

    @classmethod
    def new_game(cls):
        game = cls()
        game.load_game(GAME_FILE)


# Returns multiplier according to streak
def get_multiplier(streak):
    if streak >= 10:
        return 3.0
    elif streak >= 5:
        return 2.0
    elif streak >= 3:
        return 1.5
    return 1.0


def get_streak_label(streak):
    if streak >= 10:
        return f"🔥🔥🔥 Streak: {streak} (x3.0)"
    elif streak >= 5:
        return f"🔥🔥 Streak: {streak} (x2.0)"
    elif streak >= 3:
        return f"🔥 Streak: {streak} (x1.5)"
    elif streak > 0:
        return f"🔥 Streak: {streak}"
    return ""


def get_speed_bonus(seconds_taken, base_points):
    if seconds_taken < 3:
        return round(base_points * 0.5)
    elif seconds_taken < 6:
        return round(base_points * 0.25)
    return 0
