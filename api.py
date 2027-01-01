"""Open Trivia Database API integration for QuizCraft."""
import html
import random
import requests

API_URL = "https://opentdb.com/api.php"
CATEGORIES_URL = "https://opentdb.com/api_category.php"


class TriviaAPIError(Exception):
    """Raised when the trivia API cannot provide usable questions."""


def fetch_categories():
    """Return a list of {'id': int, 'name': str} dictionaries."""
    try:
        response = requests.get(CATEGORIES_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        if "trivia_categories" not in data:
            raise TriviaAPIError("The category response was not valid.")
        return data["trivia_categories"]
    except (requests.RequestException, ValueError) as exc:
        raise TriviaAPIError("Could not load categories. Check your internet connection.") from exc


def fetch_questions(amount=5, difficulty=None, category=None):
    """Fetch multiple-choice questions and return Question objects."""
    params = {
        "amount": amount,
        "type": "multiple",
    }
    if difficulty:
        params["difficulty"] = difficulty
    if category:
        params["category"] = category

    try:
        response = requests.get(API_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.Timeout as exc:
        raise TriviaAPIError("The request timed out. Please try again.") from exc
    except requests.ConnectionError as exc:
        raise TriviaAPIError("No internet connection. You can still use your saved decks.") from exc
    except requests.RequestException as exc:
        raise TriviaAPIError("A network error occurred while loading questions.") from exc
    except ValueError as exc:
        raise TriviaAPIError("The API returned invalid JSON data.") from exc

    response_code = data.get("response_code")
    if response_code == 1:
        raise TriviaAPIError("Not enough questions are available for those settings. Try fewer questions or another difficulty.")
    if response_code == 2:
        raise TriviaAPIError("The API received an invalid request.")
    if response_code == 3:
        raise TriviaAPIError("The API session token was not found.")
    if response_code == 4:
        raise TriviaAPIError("The API has no more questions for this session.")
    if response_code != 0:
        raise TriviaAPIError("The trivia service returned an unexpected response.")

    results = data.get("results", [])
    if not results:
        raise TriviaAPIError("No questions were returned. Please try again.")

    # Import here to avoid a circular import while models.py imports no API code.
    from models import Question

    questions = []
    for item in results:
        prompt = html.unescape(item.get("question", ""))
        correct = html.unescape(item.get("correct_answer", ""))
        incorrect = [html.unescape(answer) for answer in item.get("incorrect_answers", [])]
        choices = incorrect + [correct]
        random.shuffle(choices)
        questions.append(Question(prompt, correct, choices))
    return questions
