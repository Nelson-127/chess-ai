import sys
import chess
from ChessAI import *

def send(message):
    print(message)

def uci(ai):
    board = chess.Board()

    while True:
        uci_cmd = input().strip()
        uci_params = uci_cmd.split(" ")

        if uci_cmd == "uci":
            send("id name chessai")
            send("id author Nesi")
            send("uciok")

        elif uci_cmd == "isready":
            send("readyok")

        elif uci_cmd == "ucinewgame":
            board = chess.Board()
        
        elif uci_cmd == "quit":
            sys.exit()

        elif uci_cmd == "print":
            print(board)

        elif uci_cmd.startswith("position"):
            try:
                if uci_params[1] == "fen":
                    FEN = uci_params[2]
                elif uci_params[1] == "startpos":
                    FEN = chess.STARTING_FEN
                else:
                    raise SyntaxError("ERROR: UCI Syntax")

                moves_index = uci_cmd.find("moves")
                moves = []

                if moves_index >= 0:
                    moves = uci_cmd[moves_index:].split()[1:]
                
                board = chess.Board(FEN)
                for move in moves:
                    board.push_uci(move)
                    print(board)
            except Exception as e:
                send(f"ERROR: {str(e)}")

        elif uci_cmd.startswith("go"):
            best_move = ai.select_best_move(board)
            send(f'Best Move: {best_move}')
            return best_move 

if __name__ == "__main__":
    ai = ChessAI()
    uci(ai)