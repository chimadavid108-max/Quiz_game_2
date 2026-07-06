from datetime import datetime


class Score:
    MODE_EMOJI = {"easy": "🟢", "moderate": "🟠", "hard": "🔴", "daily": "🎯"}

    def __init__(self, mode, score):
        self.mode = mode
        self.score = int(score)
        self.__datetime = datetime.now().isoformat()

    def date(self):
        return datetime.fromisoformat(self.__datetime).strftime("%d %b %Y %H:%M")

    def match_date(self, date):
        return self.__datetime.startswith(date)

    def match_score(self, score):
        return self.score >= score

    def match_mode(self, mode):
        return self.mode.lower() == mode.lower()

    def to_dict(self):
        return {
            "mode": self.mode,
            "score": self.score,
            "datetime": self.__datetime,
        }

    @classmethod
    def from_dict(cls, data):
        score = cls(data["mode"], data["score"])
        score._Score__datetime = data["datetime"]
        return score

    def __str__(self):
        return (
            f"[{self.mode.upper()} {self.MODE_EMOJI[self.mode]}",
            f"{self.score} pts — {self.date()}",
        )
