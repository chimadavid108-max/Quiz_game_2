import sys
import time
import select
import threading
from exceptions import InvalidModeError, InvalidAnswerError
from core.game import Game, get_streak_label, get_speed_bonus, get_multiplier
from ui.display import (
    line,
    print_header,
    print_main_menu,
    print_mode_menu,
    print_search_menu,
    print_question_header,
    print_all_scores,
    print_result,
    print_stats,
    print_perfect_game,
    print_game_result,
    print_leaderboard,
)


def clear_screen():
    print("\033[H\033[2J", end="")


def progress_bar(seconds):
    print()
    for i in range(1, 21):
        time.sleep(seconds / 20)
        sys.stdout.write(f"\r  [{':' * i}{' ' * (20 - i)}] {i * 5}% ")
        sys.stdout.flush()


def mode_menu():
    while True:
        print_mode_menu()
        choice = input("  Choose: ").strip()

        if choice == "1":
            return "easy"
        elif choice == "2":
            return "moderate"
        elif choice == "3":
            return "hard"
        elif choice == "0":
            return None
        else:
            print("\n  ❌ Invalid Choice.")
            progress_bar(1.5)
            print()


def search_menu(game):
    while True:
        print_search_menu()
        choice = input("  Choose: ").strip()

        if choice == "1":
            date = input("\n  Date (YYYY-MM-DD): ").strip()
            return (game.search(lambda s: s.match_date(date)), "By date")
        elif choice == "2":
            try:
                score = int(input("\n  Score: "))
                return (game.search(lambda s: s.match_score(score)), "By score")
            except ValueError:
                print("  ❌ Score must be a number.")
                return [], "By score"
        elif choice == "3":
            mode = input("\n  Mode: ").strip().lower()
            return (game.search(lambda s: s.match_mode(mode)), "By mode")
        elif choice == "0":
            return None
        else:
            print("\n  ❌ Invalid Choice.")
            progress_bar(1.5)
            print()


def timed_input(prompt, timeout=10):
    print(prompt, end="", flush=True)

    start_time = time.time()
    stop_timer = threading.Event()

    def live_clock():
        while not stop_timer.is_set():
            elapsed = time.time() - start_time
            remaining = max(0, int(timeout - elapsed))

            sys.stdout.write(
                f"\033[s\033[F\r  ⏱  {remaining} seconds remaining\033[K\033[u"
            )
            sys.stdout.flush()

            if remaining <= 0:
                break
            time.sleep(0.2)

    clock_thread = threading.Thread(target=live_clock, daemon=True)
    clock_thread.start()

    # Wait for the user to press Enter or hit the timeout limit
    ready, _, _ = select.select([sys.stdin], [], [], timeout)

    # Signal the background thread to stop updating
    stop_timer.set()
    clock_thread.join()

    elapsed = round(time.time() - start_time, 2)

    if ready:
        user_input = sys.stdin.readline().rstrip("\n")
        return user_input, elapsed
    else:
        # Clear the input line cleanly if they ran out of time
        print()
        return None, elapsed


def play_questions(questions, base_points, mode):
    total = len(questions)
    score = 0
    streak = 0
    correct = 0
    question_num = 0

    for q, a in questions.items():
        clear_screen()
        question_num += 1
        is_correct = False
        speed_bonus = 0

        print_question_header(question_num, mode, get_streak_label(streak))
        raw, elapsed = timed_input(f"\n  {q} = ")

        if raw is None:
            print(f"\n  ❌ Time's up! Answer was: {a}")
        else:
            try:
                answer = int(raw.strip())
                is_correct = answer == a
            except ValueError:
                print("\n  ❌ Must be an integer. Counted as wrong.")
                streak = 0

        if is_correct:
            streak += 1
            correct += 1
            speed_bonus = get_speed_bonus(elapsed, base_points)
            print("\n" + line())
            print("\n  ✅ CORRECT\n")
            if speed_bonus > 0:
                print(f"  ⚡ Speed bonus: +{speed_bonus}")
            print(f"  {get_streak_label(streak)}")
        elif raw is not None:
            print("\n" + line())
            print(f"\n  ❌ WRONG\n\n  Correct Answer: {a}\n\n  🔥 Streak Lost")
            streak = 0
        else:
            streak = 0

        multiplier = get_multiplier(streak)
        earned = round(base_points * multiplier) + speed_bonus
        score += earned

        print("\n" + line() + "\n")
        input("  Press Enter... ")

    return score, total, correct


def daily_challenge(filepath, game):
    if game.has_played_today():
        print("  🎯 You've already completed today's challenge.")
        print("  Come back tomorrow!")
        return

    questions, base_points = game.generate_daily_questions()
    score, total, correct = play_questions(questions, base_points, "daily")

    clear_screen()
    print(line())
    print("  🎯 DAILY CHALLENGE COMPLETE!")
    print(line() + "\n")
    if game.is_perfect(correct, total):
        print_perfect_game()
    print_game_result(score, correct, total, "daily")

    game.add_score("daily", score)
    game.mark_daily_played()
    game.save_game(filepath)


# This function plays game using mode from terminal arguement.
# It handles easy, moderate, and hard.
# It loads and save to file
def play_mode(mode, filepath):
    game = Game()
    game.load_game(filepath)

    questions, base_points = game.generate_questions(mode)
    score, total, correct = play_questions(questions, base_points, mode)

    clear_screen()
    if game.is_perfect(correct, total):
        print_perfect_game()
    print_game_result(score, correct, total, mode)
    game.add_score(mode, score)
    game.save_game(filepath)


def check_answer(filepath, game):
    mode = mode_menu()
    if mode is None:
        return

    questions, base_points = game.generate_questions(mode)
    score, total, correct = play_questions(questions, base_points, mode)

    clear_screen()
    if game.is_perfect(correct, total):
        print_perfect_game()
    print_game_result(score, correct, total, mode)
    game.add_score(mode, score)
    game.save_game(filepath)


def run(title, filepath):
    game = Game()
    game.load_game(filepath)

    while True:
        try:
            clear_screen()
            print_header(title)
            print_main_menu()
            choice = input("  Choose: ").strip()

            if choice == "1":
                clear_screen()
                check_answer(filepath, game)

            elif choice == "2":
                clear_screen()
                print_all_scores(game)

            elif choice == "3":
                clear_screen()
                print_stats(game)

            elif choice == "4":
                clear_screen()
                search_data = search_menu(game)

                if search_data is not None:
                    result, query = search_data
                    print_result(result, query)

            elif choice == "5":
                mode = input("\n  Mode: ").strip().lower()
                scores = game.leaderboard(mode, 5)
                clear_screen()
                print_leaderboard(scores, mode)

            elif choice == "6":
                ans = input("\n  Clear all scores? (yes/no): ").strip().lower()
                if ans in ["y", "yes"]:
                    game.clear_scores()
                    game.save_game(filepath)
                    print("  🗑️ Scores deleted.")

            elif choice == "7":
                daily_challenge(filepath, game)

            elif choice == "0":
                ans = input("\n  Exit? (yes/no): ").strip().lower()
                if ans in ["y", "yes"]:
                    print("\n" + line("~"))
                    print(f"{' ' * 6}👋 Brain break time! See you next time!")
                    print(line("~"))
                    time.sleep(1)
                    break
            else:
                print("\n  ❌ Invalid input.")

        except ValueError:
            print("  ❌ Input must be a number.")
        except InvalidModeError as e:
            print(f"  ❌ {e}")
        except InvalidAnswerError as e:
            print(f"  ❌ {e}")

        input("\n  Press Enter... ")
