"""
ai.py - The Connect Four AI: evaluation functions, alpha-beta search,
and some simple opponents to test against.

How the AI picks a move
-----------------------
1. It looks ahead a few moves (the "depth") using MINIMAX:
   it assumes it picks its best move and the opponent picks
   the move that is worst for the AI.
2. ALPHA-BETA PRUNING skips branches that cannot change the
   final decision, so it can look deeper in the same time.
3. When it reaches the depth limit and the game is not over, it uses an
   EVALUATION FUNCTION to guess how good the position is.
"""

import random

from connect4 import (ROWS, COLS, EMPTY, PLAYER1, valid_moves, drop_piece,
                      is_winner, other_player)

WIN_SCORE = 1_000_000  

def build_windows():
    """Return a list of all 69 possible lines of 4 squares on the board.
    Each window is a list of 4 (row, col) pairs."""
    windows = []
    for row in range(ROWS):
        for col in range(COLS):
            # horizontal
            if col + 3 < COLS:
                windows.append([(row, col + i) for i in range(4)])
            # vertical
            if row + 3 < ROWS:
                windows.append([(row + i, col) for i in range(4)])
            # diagonal down-right ( \ )
            if row + 3 < ROWS and col + 3 < COLS:
                windows.append([(row + i, col + i) for i in range(4)])
            # diagonal up-right ( / )
            if row - 3 >= 0 and col + 3 < COLS:
                windows.append([(row - i, col + i) for i in range(4)])
    return windows


WINDOWS = build_windows()   

WEIGHTS = {
    "three": 5,         # 3 of our discs + 1 empty square in a line
    "two": 2,           # 2 of our discs + 2 empty squares in a line
    "center": 3,        # each disc in the center column
    "good_threat": 4,   # extra bonus for a "three" whose empty square is on a
                    
}


def score_for(board, player):
    """Add up the features for ONE player (used by smart_evaluate)."""
    opponent = other_player(player)
    score = 0

    # Feature 1: center column. The middle column is part of the most lines.
    center_col = COLS // 2
    center_discs = sum(1 for row in range(ROWS) if board[row][center_col] == player)
    score += WEIGHTS["center"] * center_discs

    # Features 2-4: look at every possible line of 4.
    for window in WINDOWS:
        values = [board[r][c] for (r, c) in window]
        mine = values.count(player)
        empty = values.count(EMPTY)

        if opponent in values:
            continue        # a line the opponent has blocked can never be ours

        if mine == 3 and empty == 1:
            score += WEIGHTS["three"]

            empty_square = window[values.index(EMPTY)]
            row_from_bottom = ROWS - empty_square[0]
            if player == PLAYER1 and row_from_bottom % 2 == 1:
                score += WEIGHTS["good_threat"]     # X likes odd-row threats
            elif player != PLAYER1 and row_from_bottom % 2 == 0:
                score += WEIGHTS["good_threat"]     # O likes even-row threats

        elif mine == 2 and empty == 2:
            score += WEIGHTS["two"]

    return score


def smart_evaluate(board, player):
    """OUR evaluation function: our features minus the opponent's features."""
    return score_for(board, player) - score_for(board, other_player(player))


def simple_evaluate(board, player):
    """A BASIC evaluation to compare against: for every open line,
    count our discs in it, minus the same count for the opponent."""
    opponent = other_player(player)
    score = 0
    for window in WINDOWS:
        values = [board[r][c] for (r, c) in window]
        if opponent not in values:
            score += values.count(player)
        if player not in values:
            score -= values.count(opponent)
    return score

nodes_searched = 0   # how many positions we looked at
PRUNING = True       # set to False to turn alpha-beta pruning off


def ordered_moves(board):
    """Try the center columns first: 3, 2, 4, 1, 5, 0, 6.
    Good moves found early let alpha-beta prune more branches."""
    order = [3, 2, 4, 1, 5, 0, 6]
    moves = valid_moves(board)
    return [col for col in order if col in moves]


def minimax(board, depth, alpha, beta, maximizing, ai_player, evaluate):
    """Return the score of `board` from the AI's point of view.

    depth      - how many more moves to look ahead
    alpha      - best score the AI is already sure it can get
    beta       - best score the opponent is already sure it can get
    maximizing - True if it is the AI's turn, False if it is the opponent's
    """
    global nodes_searched
    nodes_searched += 1

    opponent = other_player(ai_player)

    # 1) Is the game already over?
    if is_winner(board, ai_player):
        return WIN_SCORE + depth
    if is_winner(board, opponent):
        return -WIN_SCORE - depth
    moves = ordered_moves(board)
    if not moves:
        return 0                                   

    # 2) Out of depth? Use the evaluation function to estimate.
    if depth == 0:
        return evaluate(board, ai_player)

    # 3) Otherwise, try every move.
    if maximizing:                                  
        best = -float("inf")
        for col in moves:
            child = drop_piece(board, col, ai_player)
            best = max(best, minimax(child, depth - 1, alpha, beta, False,
                                     ai_player, evaluate))
            alpha = max(alpha, best)
            if PRUNING and alpha >= beta:
                break                              
        return best
    else:                                          
        best = float("inf")
        for col in moves:
            child = drop_piece(board, col, opponent)
            best = min(best, minimax(child, depth - 1, alpha, beta, True,
                                     ai_player, evaluate))
            beta = min(beta, best)
            if PRUNING and alpha >= beta:
                break                               
        return best


def score_moves(board, player, depth, evaluate=smart_evaluate):
    """Return a dictionary {column: score} for every legal move.
    Used by the AI to choose, and by tutor mode to show hints."""
    scores = {}
    for col in ordered_moves(board):
        child = drop_piece(board, col, player)
        scores[col] = minimax(child, depth - 1, -float("inf"), float("inf"),
                              False, player, evaluate)
    return scores


def best_move(board, player, depth, evaluate=smart_evaluate):
    """Return the column with the highest score.
    On a tie, the column closer to the center wins (it was tried first)."""
    scores = score_moves(board, player, depth, evaluate)
    return max(scores, key=scores.get)

def random_agent(board, player):
    """Picks any legal column at random."""
    return random.choice(valid_moves(board))


def rule_based_agent(board, player):
    """A simple 'casual player' strategy:
    1. If I can win right now, do it.
    2. If the opponent can win next move, block it.
    3. Otherwise play the column closest to the center."""
    opponent = other_player(player)
    for col in valid_moves(board):
        if is_winner(drop_piece(board, col, player), player):
            return col
    for col in valid_moves(board):
        if is_winner(drop_piece(board, col, opponent), opponent):
            return col
    return ordered_moves(board)[0]


def make_ai_agent(depth, evaluate=smart_evaluate):
    """Create an alpha-beta agent that searches `depth` moves ahead."""
    def agent(board, player):
        return best_move(board, player, depth, evaluate)
    agent.__name__ = f"AI(depth={depth}, eval={evaluate.__name__})"
    return agent
