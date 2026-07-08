from datetime import datetime


class Score:
    MODE_EMOJI = {"easy": "🟢", "moderate": "🟠", "hard": "🔴", "daily": "🎯"}

    def __init__(self, mode, score):
        self.mode = mode
        self.score = int(score)
        self.__datetime = datetime.now().isoformat()
    
    def get_date(self):
        return self.__datetime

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

    def _set_datetime(self, dt_string):
        self.__datetime = dt_string

    @classmethod
    def from_dict(cls, data):
        score = cls(data["mode"], data["score"])
        score._set_datetime(data["datetime"])
        return score

    def __str__(self):
        emoji = self.MODE_EMOJI[self.mode]
        return f"[{self.mode.upper()}] {emoji} {self.score} pts — {self.date()}"
