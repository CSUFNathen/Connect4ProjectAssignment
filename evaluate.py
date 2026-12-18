"""
evaluate.py - Measure how strong the AI is by playing many games.

Run it with:   python evaluate.py

For each matchup it prints wins / draws / losses, the win rate with a
95% confidence interval, the average time per move, and how many board
positions the AI searched per move. Results are also saved to results.csv.

Two fixed AIs would play the exact same game every time, so every game
starts with 2 random moves (one per player). The two sides also switch
who goes first every game, so neither side gets the first-move advantage.
"""

import csv
import math
import random
import sys
import time

import ai
from connect4 import (PLAYER1, PLAYER2, create_board, drop_piece, is_winner,
                      is_draw, valid_moves, other_player)


def play_game(agent_a, agent_b, a_goes_first, opening_moves=2):
    """Play one game. Returns ('A' | 'B' | 'draw', A's move times, A's node counts)."""
    board = create_board()
    players = {PLAYER1: agent_a, PLAYER2: agent_b} if a_goes_first \
        else {PLAYER1: agent_b, PLAYER2: agent_a}
    a_player = PLAYER1 if a_goes_first else PLAYER2

    turn = PLAYER1
    move_number = 0
    a_times, a_nodes = [], []

    while True:
        if move_number < opening_moves:
            col = random.choice(valid_moves(board))       # random opening
        else:
            ai.nodes_searched = 0
            start = time.perf_counter()
            col = players[turn](board, turn)
            if turn == a_player:
                a_times.append(time.perf_counter() - start)
                a_nodes.append(ai.nodes_searched)

        board = drop_piece(board, col, turn)
        move_number += 1

        if is_winner(board, turn):
            return ("A" if turn == a_player else "B"), a_times, a_nodes
        if is_draw(board):
            return "draw", a_times, a_nodes
        turn = other_player(turn)


def confidence_interval(wins, games):
    """95% confidence interval for a win rate (Wilson score interval)."""
    if games == 0:
        return 0.0, 0.0
    z = 1.96
    p = wins / games
    center = (p + z * z / (2 * games)) / (1 + z * z / games)
    margin = z * math.sqrt(p * (1 - p) / games + z * z / (4 * games * games)) / (1 + z * z / games)
    return max(0.0, center - margin), min(1.0, center + margin)


def run_matchup(name_a, agent_a, name_b, agent_b, games):
    """Play `games` games between A and B and return a results dictionary."""
    wins = draws = losses = 0
    all_times, all_nodes = [], []
    for game in range(games):
        result, times, nodes = play_game(agent_a, agent_b, a_goes_first=(game % 2 == 0))
        all_times += times
        all_nodes += nodes
        if result == "A":
            wins += 1
        elif result == "B":
            losses += 1
        else:
            draws += 1

    low, high = confidence_interval(wins, games)
    row = {
        "agent": name_a,
        "opponent": name_b,
        "games": games,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "win_rate": round(wins / games, 3),
        "ci_95": f"{low:.2f}-{high:.2f}",
        "avg_ms_per_move": round(1000 * sum(all_times) / max(1, len(all_times)), 1),
        "avg_nodes_per_move": round(sum(all_nodes) / max(1, len(all_nodes))),
    }
    print(f"{name_a:28s} vs {name_b:28s}  W/D/L = {wins}/{draws}/{losses}  "
          f"win rate {row['win_rate']:.0%} (95% CI {row['ci_95']})  "
          f"{row['avg_ms_per_move']} ms/move  {row['avg_nodes_per_move']} nodes/move")
    return row


def main():
    random.seed(481)                       # same random numbers every run
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 100

    our_ai = ai.make_ai_agent(4, ai.smart_evaluate)
    matchups = [
        # (name A, agent A, name B, agent B)
        ("Our AI (depth 4)", our_ai, "Random player", ai.random_agent),
        ("Our AI (depth 4)", our_ai, "Rule-based player", ai.rule_based_agent),
        ("Our AI (depth 4)", our_ai, "Simple-eval AI (depth 4)",
         ai.make_ai_agent(4, ai.simple_evaluate)),
        ("Our AI (depth 4)", our_ai, "Our AI (depth 2)", ai.make_ai_agent(2)),
        ("Our AI (depth 6)", ai.make_ai_agent(6), "Our AI (depth 4)", our_ai),
    ]

    rows = [run_matchup(a_name, a, b_name, b, games) for a_name, a, b_name, b in matchups]

    with open("results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print("\nSaved results.csv")


if __name__ == "__main__":
    main()
