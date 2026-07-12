from config import (
    VALID_MODES,
    NUM_EASY_QUESTIONS,
    NUM_MODERATE_QUESTIONS,
    NUM_HARD_QUESTIONS,
    DAILY_QUESTIONS,
)
from datetime import date
import random
from exceptions import InvalidModeError
from core.models import Score
from core.storage import load_data, save_data


class Game:
    def __init__(self):
        self.__scores = {}
        self.serial_num = 0
        self.__last_daily_date = None

    def question_generator(self, r1, r2, num_questions):
        questions = {}
        operators = ["+", "-", "*", "/"]

        while len(questions) < num_questions:
            num2 = random.randint(r1, r2)
            op = random.choice(operators)

            if op == "/":
                answer = random.randint(1, 10)
                num1 = num2 * answer
                q = f"{num1} {op} {num2}"
                if q not in questions:
                    questions[q] = answer

            else:
                num1 = random.randint(r1, r2)
                if num1 <= num2:
                    num1, num2 = num2, num1

                q = f"{num1} {op} {num2}"
                if q not in questions:
                    if op == "+":
                        questions[q] = num1 + num2
                    elif op == "-":
                        questions[q] = num1 - num2
                    elif op == "*":
                        questions[q] = num1 * num2

        return questions

    def generate_questions(self, mode):
        mode = mode.lower()
        if mode not in VALID_MODES:
            raise InvalidModeError(f"Invalid mode '{mode}'")

        if mode == "easy":
            num_questions = NUM_EASY_QUESTIONS
            r1, r2, base_point = 1, 20, 5
        elif mode == "moderate":
            num_questions = NUM_MODERATE_QUESTIONS
            r1, r2, base_point = 10, 50, 20
        elif mode == "hard":
            num_questions = NUM_HARD_QUESTIONS
            r1, r2, base_point = 50, 500, 50
        else:
            num_questions = 0
            r1, r2, base_point = 0, 0, 0

        return self.question_generator(r1, r2, num_questions), base_point

    def add_score(self, mode, score):
        score_obj = Score(mode, score)
        self.serial_num += 1
        s = self.serial_num
        self.__scores[s] = score_obj
        return score_obj

    def all_scores(self):
        return sorted(self.__scores.values(), key=lambda x: x.get_date(), reverse=False)

    def search_by_date(self, date):
        return [s for s in self.__scores.values() if s.match_date(date)]

    def search_by_score(self, score):
        return [s for s in self.__scores.values() if s.match_score(score)]

    def search_by_mode(self, mode):
        return [s for s in self.__scores.values() if s.match_mode(mode)]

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

    def is_perfect(self, correct, total):
        return correct == total

    def leaderboard(self, mode, top_n=10):
        mode_scores = [
            s for s in self.__scores.values() if s.mode.lower() == mode.lower()
        ]
        ranked = sorted(mode_scores, key=lambda s: s.score, reverse=True)
        return ranked[:top_n]

    def get_daily_seed(self):
        today = date.today().isoformat()
        return today

    def generate_daily_questions(self, num_questions=DAILY_QUESTIONS, r1=10, r2=50):
        seed = self.get_daily_seed()
        random.seed(seed)
        questions = self.question_generator(r1, r2, num_questions)
        random.seed()
        return questions, 20

    def has_played_today(self):
        today = date.today().isoformat()
        return self.__last_daily_date == today

    def mark_daily_played(self):
        self.__last_daily_date = date.today().isoformat()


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
