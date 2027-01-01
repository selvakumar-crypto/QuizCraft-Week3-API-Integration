"""Core QuizCraft classes."""
import random


class Question:
    def __init__(self, prompt, correct_answer, choices=None):
        self.prompt = prompt
        self.correct_answer = correct_answer
        self.choices = list(choices or [correct_answer])
        if correct_answer not in self.choices:
            self.choices.append(correct_answer)

    def display(self):
        print("\n" + self.prompt)
        for index, choice in enumerate(self.choices):
            print(f"  {chr(65 + index)}. {choice}")

    def is_correct(self, answer):
        return answer.strip().upper() == self.correct_answer.strip().upper()


class Deck:
    def __init__(self, name, questions=None):
        self.name = name
        self.questions = list(questions or [])

    def add_question(self, question):
        self.questions.append(question)


class QuizSession:
    def __init__(self, player_name, deck):
        self.player_name = player_name
        self.deck = deck
        self.score = 0
        self.total = len(deck.questions)
        self.mistakes = []

    def play(self):
        print(f"\n===== {self.deck.name} =====")
        if not self.deck.questions:
            print("This deck has no questions yet.")
            return 0

        questions = self.deck.questions[:]
        random.shuffle(questions)

        for number, question in enumerate(questions, start=1):
            print(f"\nQuestion {number}/{len(questions)}")
            question.display()
            valid_answers = [chr(65 + i) for i in range(len(question.choices))]
            while True:
                answer = input("Your answer (A/B/C/D): ").strip().upper()
                if answer in valid_answers:
                    break
                print("Please enter one of:", "/".join(valid_answers))

            selected = question.choices[ord(answer) - 65]
            if question.is_correct(selected):
                print("Correct!")
                self.score += 1
            else:
                print(f"Not quite. Correct answer: {question.correct_answer}")
                self.mistakes.append(question)

        print(f"\n{self.player_name}, your score: {self.score}/{self.total}")
        return self.score
