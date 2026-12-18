# Connect-Bot: An Alpha-Beta Agent for Connect Four

CPSC 481
Team: Nathen Paniagua, Cesar Fuentes

A Connect Four AI written in plain Python. It uses minimax search with
alpha-beta pruning and our own evaluation function, and has a
tutor mode that scores every column for a human player.

## How to run

Open a terminal in this folder and run:

python play.py - Play against the AI in the terminal. Type a column (1-7), h for a hint (tutor mode), or q to quit.
python test_quick.py - Checks the rules and the AI, then compares plain minimax with alpha-beta pruning. About 10 seconds
python evaluate.py - Plays 100 games per matchup and saves the results to results.csv. about 10 minutes
python evaluate.py 20 - Same, but only 20 games per matchup (a quick run). about 2 minutes 

evaluate.py uses a fixed random seed (481), so running it again with 100
games gives the same numbers as the included results.csv.

## Layout of the code


connect-bot/
   connect4.py     the board and the rules of the game
   ai.py           the AI: evaluation functions, alpha-beta search, test opponents
   play.py         play against the AI in the terminal (with tutor mode)
   evaluate.py     plays many games between agents and records the results
   test_quick.py   small tests + speed comparison (with vs. without pruning)
   results.csv     our experiment results (data we collected ourselves)
   README.md       this file


### What each file does

connect4.py - the game. The board is a list of 6 rows with 7 squares
each (0 = empty, 1 = X, who moves first, 2 = O). Row 0 is the top.
Functions: create_board, valid_moves, drop_piece (returns a new board
instead of changing the old one), is_winner, is_draw, print_board.

ai.py - the AI. Four parts:
1. WINDOWS: the 69 possible lines of 4 on the board (24 horizontal,
   21 vertical, 24 diagonal), built once.
2. Evaluation functions that score a board for a player:
   - smart_evaluate (ours): +5 for a line with 3 of our discs and 1 empty
     square, +2 for 2 discs and 2 empty squares, +3 per disc in the center
     column, and +4 extra when a 3-disc line's empty square is on a row that
     favors us (odd rows for X, even rows for O: "threat").
     The final score is our points minus the opponent's points.
     The weights are in the WEIGHTS dictionary.
   - simple_evaluate (baseline): just counts our discs in each open line.
3. minimax: minimax search with alpha-beta pruning, cut off at a set depth.
   Columns are tried center-first, which helps the pruning. Set
   PRUNING = False to turn pruning off (used by test_quick.py).
   best_move picks a move; score_moves returns a score for every column
   (used by tutor mode).
4. Agents (opponents), each a function (board, player) -> column:
   random_agent, rule_based_agent (win if possible, else block, else play
   center) and make_ai_agent(depth, evaluate).

play.py - the terminal game. Asks who goes first, then alternates
between the human and the AI (depth 5). Typing h shows tutor mode: the
score of every legal column and the suggested move.

evaluate.py - the experiments. Plays 5 matchups of 100 games each.
Players switch who goes first every game, and every game starts with 2 random
moves so the AIs don't replay the same game. For each matchup it prints and
saves wins, draws, losses, the win rate with a 95% confidence interval, the
average time per move and the average number of positions searched per move.

test_quick.py - tests. Checks wins in every direction, full columns,
and that the AI takes a win and blocks a loss. It then compares plain minimax
with alpha-beta pruning at depths 2-6 and checks both pick the same move.

## Data

results.csv is the only data file. We created it ourselves by running
evaluate.py. Columns: agent, opponent, games, wins, draws,
losses, win_rate, ci_95, avg_ms_per_move, avg_nodes_per_move.

## Results (from results.csv)

Matchup (100 games each) | Wins | Draws | Losses |
| Our AI (depth 4) vs random player | 100 | 0 | 0 |
| Our AI (depth 4) vs rule-based player | 93 | 7 | 0 |
| Our AI vs simple-evaluation AI (both depth 4) | 51 | 12 | 37 |
| Our AI depth 4 vs depth 2 | 55 | 14 | 31 |
| Our AI depth 6 vs depth 4 | 37 | 26 | 37 |

## References

- S. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed., Pearson, 2020 (Chapter 5, adversarial search).
- aima-python, code for the textbook: https://github.com/aimacode/aima-python.
- V. Allis, *A Knowledge-based Approach of Connect-Four*, M.Sc. thesis, Vrije Universiteit Amsterdam, 1988.
