from config import DIVIDER_WIDTH as dw

DIFFICULTY_COLORS = {
    "easy": "🟢 Easy",
    "moderate": "🟠 Moderate",
    "hard": "🔴 Hard",
    "daily": "🎯 Daily",
}


def line(char="=", width=dw):
    return char * width


def print_header(title):
    print("\n" + line())
    print(f"{' ' * 15}🔢 {title.upper()}")
    print(line() + "\n")


def print_main_menu():
    print("  1. 🧩 Start game")
    print("  2. 📄 View scores")
    print("  3. 📊 Statistics")
    print("  4. 🔍 Search scores")
    print("  5. 🏆 Leaderboard")
    print("  6. 🗑 Clear all scores")
    print("  7. 🎯 Daily Challenge")
    print("  0. 👋 Exit")
    print("\n" + line())


def print_mode_menu():
    print("\n" + line())
    print(f"{' ' * 15}MODES")
    print(line())
    print("  1. Easy")
    print("  2. Moderate")
    print("  3. Hard")
    print("  0. Back")
    print(line())


def print_search_menu():
    print("\n" + line())
    print(f"{' ' * 15}SEARCH")
    print(line())
    print("  1. By date")
    print("  2. By score")
    print("  3. By mode")
    print("  0. Back")
    print(line())


def print_question_header(question_num, mode, streak_label):
    print(line())
    print(f"  QUESTION {question_num} | {DIFFICULTY_COLORS[mode]} | {streak_label}")
    print(line() + "\n")


def print_all_scores(game):
    print(line())
    print(f"{' ' * 15}📑 ALL SCORES")
    print(line())

    if not game.all_scores():
        print("  No played game.")
        print(line())
    else:
        for s in game.all_scores():
            print(f"  {s}")
            print(line("—"))


def print_result(result, query):
    print(line())
    print(f"{' ' * 15}🔎 RESULT ({len(result)}) — {query}")
    print(line())

    if not result:
        print("  No match found.")
        print(line())
    else:
        for s in result:
            print(f"  {s}")
            print(line())


def print_stats(game):
    print(line())
    print(f"{' ' * 15}📊 STATISTICS")
    print(line() + "\n")
    
    print("   " + line("—", 49))
    print(f"  | {'Mode':<8} |  {'Games':<6} | {'Total':<7} | {'Best':<6} | {'Average':<7} |")
    print("  |" + line("—", 49) + "|")
    for m, t in game.stats().items():
        print(
            f"  | {m.upper():<8} |  {t['games']:>6} | {t['total']:>7} |",
            f"{t['best']:>6} | {t['average']:>7} |"           )
    print("   " + line("—", 49))


def print_perfect_game():
    print(line())
    print(f"🌟  PERFECT GAME!  🌟".center(53))
    print("Every answer was correct!".center(53))
    print(line() + "\n")


def print_game_result(score, correct, total, mode):
    print(line())
    print(f"{' ' * 15}🏁  GAME OVER — {mode.upper()}")
    print(line() + "\n")
    print(f"  Final Score : {score} pts")
    print(f"  Correct     : {correct}/{total}")
    accuracy = round((correct / total) * 100)
    print(f"  Accuracy    : {accuracy}%")
    print("\n" + line())


def print_leaderboard(scores, mode):
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}

    print(line())
    print(f"{' ' * 15}🏆  LEADERBOARD — {mode.upper()}")
    print(line() + "\n")

    if not scores:
        print("  No scores yet for this mode.")
    else:
        for rank, s in enumerate(scores, start=1):
            medal = medals.get(rank, "  ")
            print(f"  {medal} #{rank:<3} {s.score:>5} pts   {s.date()}")

    print("\n" + line())
