"""
test_quick.py - Quick checks that the rules and the AI work.
If everything is fine it prints "All tests passed!" and a speed table.
"""

import time

import ai
from connect4 import (PLAYER1, PLAYER2, create_board, drop_piece, is_winner,
                      valid_moves)


def test_rules():
    # There are exactly 69 possible lines of 4 on a 7x6 board.
    assert len(ai.WINDOWS) == 69

    # Vertical win: 4 X discs stacked in column 0.
    board = create_board()
    for _ in range(4):
        board = drop_piece(board, 0, PLAYER1)
    assert is_winner(board, PLAYER1)
    assert not is_winner(board, PLAYER2)

    # Diagonal win: X discs on a staircase built with O discs underneath.
    board = create_board()
    for col in range(4):
        for _ in range(col):
            board = drop_piece(board, col, PLAYER2)
        board = drop_piece(board, col, PLAYER1)
    assert is_winner(board, PLAYER1)

    # A full column is no longer a legal move.
    board = create_board()
    for i in range(6):
        board = drop_piece(board, 3, PLAYER1 if i % 2 == 0 else PLAYER2)
    assert 3 not in valid_moves(board)


def test_ai():
    # X has three in a row on the bottom (columns 0, 1, 2).
    board = create_board()
    for col in (0, 1, 2):
        board = drop_piece(board, col, PLAYER1)
    assert ai.best_move(board, PLAYER1, 4) == 3, "AI should take the win"
    assert ai.best_move(board, PLAYER2, 4) == 3, "AI should block the win"
    assert ai.rule_based_agent(board, PLAYER2) == 3


def search_once(depth, pruning):
    """Pick a first move on an empty board. Returns (move, positions, seconds)."""
    ai.PRUNING = pruning
    ai.nodes_searched = 0
    start = time.time()
    move = ai.best_move(create_board(), PLAYER1, depth)
    seconds = time.time() - start
    ai.PRUNING = True                      # always switch pruning back on
    return move, ai.nodes_searched, seconds


def speed_table():
    """Compare plain minimax with alpha-beta pruning on an empty board."""
    print("depth | plain minimax: positions, seconds | alpha-beta: positions, seconds")
    for depth in (2, 4, 5, 6):
        move_a, nodes_a, sec_a = search_once(depth, pruning=False)
        move_b, nodes_b, sec_b = search_once(depth, pruning=True)
        # Pruning must never change which move is chosen, only the speed.
        assert move_a == move_b
        print(f"{depth:5d} | {nodes_a:13d} {sec_a:8.2f}         | "
              f"{nodes_b:10d} {sec_b:8.2f}")


if __name__ == "__main__":
    test_rules()
    test_ai()
    print("All tests passed!\n")
    speed_table()
