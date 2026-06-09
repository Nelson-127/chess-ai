import chess
from heuristics.heuristicsv1 import *

class ChessAI:

    def __init__(self, depth=3, ai_color=chess.WHITE):
        self.depth = depth
        self.color = ai_color
        self.last_piece_moved = None 
        
    def get_evaluation_percentage(self, board):
        raw_eval = self.evaluate_board(board)
        normalized_eval = max(-1, min(1, raw_eval / 10000))
        return normalized_eval

    def evaluate_board(self, board):
        if board.is_checkmate():
            return 9999 if not board.turn == self.color else -9999
        if board.is_stalemate():
            return 0
        if board.is_insufficient_material():
            return 0
        
        eval = 0
        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece:
                piece_type = piece.piece_type
                color = piece.color
                value = 0
                
                if piece_type == chess.PAWN:
                    value = 100 + self.get_position_value(piece_type, square, color, board)
                elif piece_type == chess.KNIGHT:
                    value = 320 + self.get_position_value(piece_type, square, color, board)
                elif piece_type == chess.BISHOP:
                    value = 330 + self.get_position_value(piece_type, square, color, board) 
                elif piece_type == chess.ROOK: 
                    value = 500 + self.get_position_value(piece_type, square, color, board)
                elif piece_type == chess.QUEEN:
                    value = 900 + self.get_position_value(piece_type, square, color, board)
                elif piece_type == chess.KING:
                    value = 20000 + self.get_position_value(piece_type, square, color, board)

                eval += value if color == self.color else -value

        mobility = mobility_score(board)
        eval += mobility if board.turn == self.color else -mobility

        return eval

    def get_position_value(self, piece_type, square, color, board):
        endGame = endgame_check(board)
        piece_key = ''
        if piece_type == chess.KING:
            piece_key = 'kingStart' if not endGame else 'kingEnd'
        elif piece_type == chess.PAWN:
            piece_key = 'pawns' if not endGame else 'pawnsEnd'
        elif piece_type == chess.ROOK:
            piece_key = 'rooks'
        elif piece_type == chess.KNIGHT:
            piece_key = 'knights'
        elif piece_type == chess.BISHOP:
            piece_key = 'bishops'
        else:
            piece_key = 'queen'

        table = materialHeuristics[piece_key]
        if color == chess.BLACK:
            table = list(reversed(table)) 
        return table[square]

    def minimax(self, board, depth, alpha, beta, maximizing_player):
        if depth == 0 or board.is_game_over():
            return self.evaluate_board(board)

        if maximizing_player:
            max_eval = -float('inf')
            for move in board.legal_moves:
                board.push(move)
                eval = self.minimax(board, depth - 1, alpha, beta, False)
                board.pop()
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval) 
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move in board.legal_moves:
                board.push(move)
                eval = self.minimax(board, depth - 1, alpha, beta, True)
                board.pop()
                min_eval = min(min_eval, eval)
                beta = min(beta, eval) 
                if beta <= alpha:
                    break
            return min_eval

    def select_best_move(self, board):
        best_move = None
        best_value = -float('inf')
        for move in board.legal_moves:
            board.push(move)
            move_value = self.minimax(board, self.depth - 1, -float('inf'), float('inf'), False)
            board.pop()

            if move_value > best_value:
                best_value = move_value
                best_move = move

        return best_move

    
