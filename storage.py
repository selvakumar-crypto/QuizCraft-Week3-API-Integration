"""JSON storage helpers for decks and player progress."""
import json
from pathlib import Path
from models import Question, Deck

BASE_DIR = Path(__file__).resolve().parent
DECKS_FILE = BASE_DIR / "decks.json"
PROGRESS_FILE = BASE_DIR / "progress.json"


def load_decks():
    if not DECKS_FILE.exists():
        return []
    try:
        data = json.loads(DECKS_FILE.read_text(encoding="utf-8"))
        decks = []
        for deck_data in data:
            questions = [
                Question(q["prompt"], q["correct_answer"], q["choices"])
                for q in deck_data.get("questions", [])
            ]
            decks.append(Deck(deck_data["name"], questions))
        return decks
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"Warning: Could not read decks.json ({exc}). Starting with no decks.")
        return []


def save_decks(decks):
    data = []
    for deck in decks:
        data.append({
            "name": deck.name,
            "questions": [
                {
                    "prompt": q.prompt,
                    "correct_answer": q.correct_answer,
                    "choices": q.choices,
                }
                for q in deck.questions
            ],
        })
    DECKS_FILE.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")


def save_result(player_name, deck_name, score, total):
    progress = {}
    if PROGRESS_FILE.exists():
        try:
            progress = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            progress = {}

    progress.setdefault(player_name, [])
    progress[player_name].append({
        "deck": deck_name,
        "score": score,
        "total": total,
    })
    PROGRESS_FILE.write_text(json.dumps(progress, indent=4), encoding="utf-8")


def show_progress(player_name):
    if not PROGRESS_FILE.exists():
        print("No quiz history yet.")
        return
    try:
        progress = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        print("Progress file could not be read.")
        return

    records = progress.get(player_name, [])
    if not records:
        print("No quiz history found for this player.")
        return
    print(f"\n--- {player_name}'s quiz history ---")
    for item in records:
        print(f"{item['deck']}: {item['score']}/{item['total']}")
