"""QuizCraft command-line application: local decks + online trivia."""
from api import fetch_questions, fetch_categories, TriviaAPIError
from models import Deck, QuizSession
from storage import load_decks, save_decks, save_result, show_progress


def choose_number(prompt, minimum, maximum, default):
    value = input(f"{prompt} ({minimum}-{maximum}, Enter={default}): ").strip()
    if not value:
        return default
    try:
        number = int(value)
        if minimum <= number <= maximum:
            return number
    except ValueError:
        pass
    print(f"Invalid number. Using {default}.")
    return default


def choose_difficulty():
    print("\nDifficulty: 1. Any  2. Easy  3. Medium  4. Hard")
    options = {"1": None, "2": "easy", "3": "medium", "4": "hard"}
    return options.get(input("Choose difficulty (1-4): ").strip(), None)


def choose_category():
    try:
        categories = fetch_categories()
    except TriviaAPIError as error:
        print(f"\n{error}")
        return None

    print("\nAvailable categories:")
    for index, category in enumerate(categories, start=1):
        print(f"{index}. {category['name']}")
    print("0. Any category")
    choice = input("Choose category number: ").strip()
    if choice == "0" or not choice:
        return None
    try:
        selected = categories[int(choice) - 1]
        return selected["id"]
    except (ValueError, IndexError):
        print("Invalid category. Using any category.")
        return None


def run_session(player_name, deck):
    session = QuizSession(player_name, deck)
    score = session.play()
    if session.total:
        save_result(player_name, deck.name, score, session.total)


def play_local_quiz(player_name, decks):
    if not decks:
        print("No local decks are available.")
        return
    print("\nYour decks:")
    for index, deck in enumerate(decks, start=1):
        print(f"{index}. {deck.name} ({len(deck.questions)} questions)")
    try:
        selected = int(input("Choose a deck: ")) - 1
        if selected < 0 or selected >= len(decks):
            raise ValueError
    except ValueError:
        print("Invalid deck selection.")
        return
    run_session(player_name, decks[selected])


def online_quiz(player_name, decks):
    amount = choose_number("How many questions?", 1, 20, 5)
    difficulty = choose_difficulty()
    category = choose_category()
    print("\nLoading online questions...")
    try:
        questions = fetch_questions(amount, difficulty, category)
    except TriviaAPIError as error:
        print(f"\nOnline quiz unavailable: {error}")
        print("You can continue with your saved local decks.")
        return

    deck_name = "Online Trivia"
    if difficulty:
        deck_name += f" - {difficulty.title()}"
    deck = Deck(deck_name, questions)
    run_session(player_name, deck)

    save_choice = input("\nSave this online round as a deck for offline use? (y/n): ").strip().lower()
    if save_choice == "y":
        custom_name = input("Enter a name for this deck: ").strip() or deck_name
        deck.name = custom_name
        decks.append(deck)
        try:
            save_decks(decks)
            print(f"Saved '{custom_name}' in decks.json.")
        except OSError as error:
            print(f"Could not save deck: {error}")


def main():
    print("===================================")
    print("       Welcome to QuizCraft        ")
    print("  Flashcard & Quiz Trainer - Week 3")
    print("===================================")
    player_name = input("Enter your name: ").strip() or "Player"
    decks = load_decks()

    while True:
        print("\n========== MAIN MENU ==========")
        print("1. Play a local quiz")
        print("2. Online quiz (Open Trivia DB)")
        print("3. View my statistics")
        print("4. Quit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            play_local_quiz(player_name, decks)
        elif choice == "2":
            online_quiz(player_name, decks)
        elif choice == "3":
            show_progress(player_name)
        elif choice == "4":
            print("Thanks for playing QuizCraft. Goodbye!")
            break
        else:
            print("Please choose 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()
