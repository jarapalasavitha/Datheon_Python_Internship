import random

WORDS = [
    "python", "pantheon", "variable", "function", "keyboard", "program",
    "library", "network", "compiler", "algorithm", "database", "terminal",
    "developer", "internet", "software", "loop", "string", "module",
]

MAX_MISTAKES = 6

STAGES = [
    """
  +---+
  |   |
      |
      |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
      |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
  |   |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|\\  |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|\\  |
 /    |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|\\  |
 / \\  |
      |
=========""",
]


def load_words(path="words.txt"):
    """Load words from a file if present, else use the built-in list."""
    try:
        with open(path) as f:
            words = [w.strip().lower() for w in f if w.strip().isalpha() and len(w.strip()) > 3]
        return words or WORDS
    except FileNotFoundError:
        return WORDS


def mask_word(word, guessed):
    return " ".join(c if c in guessed else "_" for c in word)


def get_guess(guessed):
    while True:
        guess = input("Guess a letter: ").strip().lower()
        if len(guess) != 1 or not guess.isalpha():
            print("Please enter a single letter.")
        elif guess in guessed:
            print("You already guessed that letter. No penalty!")
        else:
            return guess


def show_status(word, guessed, mistakes):
    print(STAGES[mistakes])
    print("\nWord:", mask_word(word, guessed))
    print("Guessed:", " ".join(sorted(guessed)) or "-")
    print(f"Mistakes: {mistakes}/{MAX_MISTAKES}\n")


def play(words):
    word = random.choice(words)
    guessed = set()
    mistakes = 0

    while mistakes < MAX_MISTAKES:
        show_status(word, guessed, mistakes)
        guess = get_guess(guessed)
        guessed.add(guess)

        if guess in word:
            print("Correct!")
            if all(c in guessed for c in word):
                show_status(word, guessed, mistakes)
                print("*** YOU WIN! The word was:", word.upper(), "***")
                return
        else:
            mistakes += 1
            print("Wrong!")

    show_status(word, guessed, mistakes)
    print("*** GAME OVER! The word was:", word.upper(), "***")


def main():
    words = load_words()
    print("=== HANGMAN ===")
    while True:
        play(words)
        if input("\nPlay again? (y/n): ").strip().lower() != "y":
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
