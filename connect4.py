"""
connect4.py - The Connect Four board and rules.

The board is a list of 6 rows, and each row is a list of 7 numbers:
    0 = empty square
    1 = Player 1's disc (shown as X, always moves first)
    2 = Player 2's disc (shown as O)

Row 0 is the TOP of the board and row 5 is the BOTTOM, so the board
prints the same way it looks in real life.
"""

ROWS = 6
COLS = 7

EMPTY = 0
PLAYER1 = 1   # X, moves first
PLAYER2 = 2   # O


def create_board():
    """Return a new, empty 6 x 7 board."""
    return [[EMPTY] * COLS for _ in range(ROWS)]


def other_player(player):
    """Return the opponent of the given player."""
    if player == PLAYER1:
        return PLAYER2
    return PLAYER1


def valid_moves(board):
    """Return the list of columns (0-6) that still have room for a disc.
    A column is full when its top square (row 0) is taken."""
    return [col for col in range(COLS) if board[0][col] == EMPTY]


def drop_piece(board, col, player):
    """Drop a disc into a column and return the NEW board.

    We copy the board instead of changing it. This keeps the code simple:
    the AI can try a move without having to undo it afterwards.
    """
    new_board = [row[:] for row in board]   # copy every row
    # Start at the bottom row and move up until we find an empty square.
    for row in range(ROWS - 1, -1, -1):
        if new_board[row][col] == EMPTY:
            new_board[row][col] = player
            return new_board
    raise ValueError(f"Column {col} is full")


def is_winner(board, player):
    """Return True if `player` has 4 in a row anywhere on the board."""
    # Check horizontal lines (left to right)
    for row in range(ROWS):
        for col in range(COLS - 3):
            if all(board[row][col + i] == player for i in range(4)):
                return True

    # Check vertical lines (top to bottom)
    for row in range(ROWS - 3):
        for col in range(COLS):
            if all(board[row + i][col] == player for i in range(4)):
                return True

    # Check diagonals going down and to the right ( \ )
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            if all(board[row + i][col + i] == player for i in range(4)):
                return True

    # Check diagonals going up and to the right ( / )
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            if all(board[row - i][col + i] == player for i in range(4)):
                return True

    return False


def is_draw(board):
    """The game is a draw when the board is full and nobody has won."""
    return len(valid_moves(board)) == 0


def game_over(board):
    """Return True if someone has won or the board is full."""
    return is_winner(board, PLAYER1) or is_winner(board, PLAYER2) or is_draw(board)


def print_board(board):
    """Print the board with column numbers 1-7 underneath."""
    symbols = {EMPTY: ".", PLAYER1: "X", PLAYER2: "O"}
    print()
    for row in board:
        print(" " + " ".join(symbols[square] for square in row))
    print(" " + " ".join(str(col + 1) for col in range(COLS)))
    print()
