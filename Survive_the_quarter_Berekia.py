# Berekia GUMEDZOE - Group 4 (Scenario File A)
#
# QUESTION 1 - What goes in?
# The input file is scenarios_A.csv. It uses a tab character (\t) as its separator and has 14 columns per row: 
# column 0 is the scenario number, column 1 is the situation description, columns 2-4 are the texts for options A, B, and C,
# columns 5-7 are the budget changes (integers), columns 8-10 are the reputation changes (integers),
# and columns 11-13 are the feedback messages for each option.
#
# QUESTION 2 - What happens? (Steps of one day, in order)
# 1. Display the current day number, remaining budget, and current reputation.
# 2. Display the day's situation and the three choices (A, B, and C).
# 3. Ask the player to enter A, B, or C, looping until a valid input is given.
# 4. Update the budget and reputation using the chosen option's values, capping reputation at 100.
# 5. Print the feedback line and the exact budget/reputation changes, and record the day in history.
# 6. Check if budget <= 0 or reputation <= 0; if so, fire the player and stop the game immediately.
#
# QUESTION 3 - What comes out?
# At the end of the game, the player sees whether they got fired (and which gauge hit zero) or survived all 10 days,
# along with their final budget, reputation, calculated score, title (from Eternal Intern to Viral Legend),
# and their best and worst moves based on reputation change. One new row is also appended to results.csv with:
# name, final budget, final reputation, final title, and the current date (YYYY-MM-DD).
#
# QUESTION 4 - What could go wrong?
# 1. The player types an invalid key (like "D", a number, or presses Enter): handled with a while loop that keeps asking until A, B, or C is entered.
# 2. Reputation exceeds 100 after a big gain: handled by capping reputation with min(100, reputation).
# 3. Budget or reputation drops to 0 or below mid-game: handled by breaking out of the 10-day loop immediately and awarding the "Fired" outcome.
# 4. scenarios_A.csv is missing or empty: handled with a try/except block that prints a clear message instead of crashing.
#
# CHOSEN FEATURE - Feature (d): Difficulty Mode
# I chose the difficulty setting because it lets players replay the game with higher stakes (6,000 EUR on hard)
# or test riskier marketing strategies (15,000 EUR on easy), making the budget management much more dynamic.

import csv
import random
from datetime import date


# Load all scenarios from the tab-separated CSV file and store options as tuples
def load_scenarios(filename):
    scenarios = []
    try:
        with open(filename, mode="r", encoding="utf-8", newline="") as file:
            reader = csv.reader(file, delimiter="\t")
            for row in reader:
                # Skip empty lines or a header row if one exists
                if len(row) < 14 or not row[0].strip().isdigit():
                    continue

                # Store each option as a tuple: (text, budget_change, reputation_change, feedback)
                option_a = (row[2].strip(), int(row[5]), int(row[8]), row[11].strip())
                option_b = (row[3].strip(), int(row[6]), int(row[9]), row[12].strip())
                option_c = (row[4].strip(), int(row[7]), int(row[10]), row[13].strip())

                scenario = {
                    "id": int(row[0]),
                    "situation": row[1].strip(),
                    "options": {
                        "A": option_a,
                        "B": option_b,
                        "C": option_c,
                    },
                }
                scenarios.append(scenario)
    except FileNotFoundError:
        print(f"Error: Could not find '{filename}'. Make sure it is in the same folder.")
    return scenarios


# Ask the player for difficulty and return the starting budget
def choose_difficulty():
    while True:
        choice = input("Choose difficulty - Easy (15,000 EUR), Normal (10,000 EUR), or Hard (6,000 EUR) [E/N/H]: ").strip().upper()
        if choice in ("E", "EASY"):
            return 15000
        elif choice in ("N", "NORMAL", ""):
            return 10000
        elif choice in ("H", "HARD"):
            return 6000
        print("Please type E, N, or H.")


# Ask the player for A, B, or C until a valid choice is entered
def get_player_choice():
    choice = input("Your choice (A, B or C): ").strip().upper()
    while choice not in ("A", "B", "C"):
        choice = input("Please type A, B or C: ").strip().upper()
    return choice


# Apply the selected option's tuple values to budget and reputation and return updated gauges
def apply_choice(budget, reputation, option_tuple):
    _, budget_change, rep_change, feedback = option_tuple
    budget += budget_change
    reputation = min(100, reputation + rep_change)

    print(f"\n{feedback}")
    print(f"Budget {budget_change:+d} EUR, Reputation {rep_change:+d}")
    return budget, reputation


# Determine the player's final title based on gauges and final score
def get_final_title(budget, reputation):
    if budget <= 0 or reputation <= 0:
        return "Fired", 0

    score = reputation + budget // 200
    if score < 95:
        title = "Eternal Intern"
    elif score <= 119:
        title = "Growth Hacker"
    elif score <= 139:
        title = "CMO Material"
    else:
        title = "Viral Legend"
    return title, score


# Append one summary line for the finished game into results.csv
def save_result(filename, name, budget, reputation, title):
    today_str = date.today().isoformat()
    with open(filename, mode="a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([name, budget, reputation, title, today_str])


# Main game loop coordinating setup, 10 days of play, and end-of-game summary
def play_game():
    scenarios = load_scenarios("scenarios_A.csv")
    if len(scenarios) < 10:
        print("Not enough scenarios loaded to play a 10-day game.")
        return

    print("=== WELCOME TO CROISSANT ROCKET: SURVIVE THE QUARTER ===")
    player_name = input("Enter your name: ").strip()
    while not player_name:
        player_name = input("Please enter your name: ").strip()

    budget = choose_difficulty()
    reputation = 50
    history = []  # List of tuples: (reputation_change, day_number, option_text)

    # Shuffle scenarios and pick 10 days
    random.shuffle(scenarios)
    selected_scenarios = scenarios[:10]

    fired_reason = ""

    for day in range(1, 11):
        current = selected_scenarios[day - 1]
        print(f"\n--- Day {day} ---")
        print(f"[Budget: {budget} EUR | Reputation: {reputation}/100]")
        print(current["situation"])
        print(f"A: {current['options']['A'][0]}")
        print(f"B: {current['options']['B'][0]}")
        print(f"C: {current['options']['C'][0]}")

        choice_key = get_player_choice()
        chosen_option = current["options"][choice_key]

        # Unpack the returned tuple from apply_choice
        budget, reputation = apply_choice(budget, reputation, chosen_option)

        # Save tuple with reputation change first so max()/min() compare by reputation impact
        history.append((chosen_option[2], day, chosen_option[0]))

        # Check immediate game-over condition
        if budget <= 0 and reputation <= 0:
            fired_reason = "both your budget and reputation hit zero!"
            break
        elif budget <= 0:
            fired_reason = "you ran out of budget!"
            break
        elif reputation <= 0:
            fired_reason = "your reputation dropped to zero!"
            break

    # End-of-game summary
    print("\n========================================")
    title, score = get_final_title(budget, reputation)

    if title == "Fired":
        print(f"GAME OVER, {player_name}! You are FIRED because {fired_reason}")
        print(f"Final budget: {budget} EUR | Final reputation: {reputation}/100")
    else:
        print("Quarter survived!")
        print(f"Budget left: {budget} EUR, reputation: {reputation}/100")
        print(f"Final score: {score}")
        print(f"{player_name}, your title: {title}")

    if history:
        best_move = max(history)
        worst_move = min(history)
        print(f"Best move: day {best_move[1]}, \"{best_move[2]}\" ({best_move[0]:+d})")
        print(f"Worst move: day {worst_move[1]}, \"{worst_move[2]}\" ({worst_move[0]:+d})")

    save_result("results.csv", player_name, budget, reputation, title)
    print("Saved in results.csv")


if __name__ == "__main__":
    play_game()
