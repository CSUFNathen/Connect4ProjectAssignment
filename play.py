"""
play.py - Play Connect Four against the AI in the terminal.

Run it with:   python play.py

On your turn, type a column number (1-7), or:
    h  = hint (tutor mode: the AI scores every column for you)
    q  = quit
"""

from connect4 import (PLAYER1, PLAYER2, create_board, valid_moves, drop_piece,
                      is_winner, is_draw, other_player, print_board)
from ai import best_move, score_moves, WIN_SCORE

AI_DEPTH = 5   # how many moves ahead the AI looks (higher = stronger but slower)


def describe(score):
    """Turn a raw score into words a beginner can read."""
    if score >= WIN_SCORE:
        return "winning!"
    if score <= -WIN_SCORE:
        return "losing (the AI can force a win)"
    return f"score {score:+d}"


def show_hint(board, player):
    """Tutor mode: show the score of every legal column, best first."""
    scores = score_moves(board, player, AI_DEPTH)
    print("Tutor mode - higher is better for you:")
    for col, score in sorted(scores.items(), key=lambda item: -item[1]):
        print(f"   column {col + 1}: {describe(score)}")
    best = max(scores, key=scores.get)
    print(f"   Suggested move: column {best + 1}")


def ask_human_move(board, player):
    """Keep asking until the human types a legal column (or quits)."""
    while True:
        text = input("Your move (1-7, h = hint, q = quit): ").strip().lower()
        if text == "q":
            return None
        if text == "h":
            show_hint(board, player)
            continue
        if text.isdigit() and int(text) - 1 in valid_moves(board):
            return int(text) - 1
        print("That is not a legal column, try again.")


def main():
    print("Welcome to Connect-Bot! X moves first.")
    answer = input("Do you want to go first? (y/n): ").strip().lower()
    human = PLAYER1 if answer.startswith("y") else PLAYER2
    ai = other_player(human)

    board = create_board()
    turn = PLAYER1
    print_board(board)

    while True:
        if turn == human:
            col = ask_human_move(board, human)
            if col is None:
                print("Bye!")
                return
        else:
            print(f"AI is thinking (depth {AI_DEPTH})...")
            col = best_move(board, ai, AI_DEPTH)
            print(f"AI plays column {col + 1}")

        board = drop_piece(board, col, turn)
        print_board(board)

        if is_winner(board, turn):
            print("You win!" if turn == human else "The AI wins!")
            return
        if is_draw(board):
            print("It's a draw!")
            return
        turn = other_player(turn)


if __name__ == "__main__":
    main()
