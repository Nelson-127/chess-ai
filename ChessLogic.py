import chess
import chess.svg
from ChessAI import *
from PyQt6.QtWidgets import QMessageBox, QDialog
from PyQt6.QtCore import Qt, QTimer

class ChessLogic:
    def __init__(self):
        self.board = chess.Board()
        self.ui = None
        self.selected_square = None
        self.game_over = False
        self.board_flipped = False
        self.ai = ChessAI(depth=7, ai_color=chess.BLACK)
        self.board_style = """
            .square.light { fill: #f0d9b5; }
            .square.dark { fill: #b58863; }
            .square.light.lastmove { fill: #cdd16a; }
            .square.dark.lastmove { fill: #aaa23b; }
            .square.light.selected { fill: #2f8f5f; }
            .square.dark.selected { fill: #2f8f5f; }
        """
        
    def set_ui(self, ui):
        self.ui = ui
        
    def update_ui(self):
        if self.ui:
            self.ui.update_board()
            
    def get_board_svg(self):
        if not self.board:
            return ""
            
        squares = chess.SquareSet()
        
        if self.selected_square is not None:
            squares.add(self.selected_square)
            legal_moves = self.get_legal_moves(self.selected_square)
            for move in legal_moves:
                squares.add(move)
        
        return chess.svg.board(
            board=self.board,
            size=600,
            coordinates=True,
            lastmove=self.board.peek() if self.board.move_stack else None,
            squares=squares,
            style=self.board_style,
            orientation=chess.BLACK if self.board_flipped else chess.WHITE
        ).encode('UTF-8')
        
    def handle_mouse_press(self, e, widget_geometry):
        if not widget_geometry.contains(e.pos()) or e.button() != Qt.MouseButton.LeftButton:
            return
            
        local_pos = e.pos() - widget_geometry.topLeft()
        square = self.get_square_at(local_pos.x(), local_pos.y())
        if square is not None:
            self.handle_square_click(square)
            
    def handle_square_click(self, square):
        if self.game_over:
            return
            
        if self.selected_square is None:
            piece = self.board.piece_at(square)
            if piece and piece.color == self.board.turn:
                self.selected_square = square
        else:
            if square in self.get_legal_moves(self.selected_square):
                self.make_move(self.selected_square, square)
            else:
                piece = self.board.piece_at(square)
                self.selected_square = square if piece and piece.color == self.board.turn else None
                
        self.update_ui()
        
    def get_square_at(self, x, y):
        square_size = 600 / 8.0
        file_coord = int(x / square_size)
        rank_coord = 7 - int(y / square_size)
        
        if self.board_flipped:
            file_coord = 7 - file_coord
            rank_coord = 7 - rank_coord
            
        return chess.square(file_coord, rank_coord) if 0 <= file_coord <= 7 and 0 <= rank_coord <= 7 else None
        
    def get_legal_moves(self, square):
        if not self.board or square is None:
            return []
            
        piece = self.board.piece_at(square)
        if not piece or piece.color != self.board.turn:
            return []
            
        return [move.to_square for move in self.board.legal_moves if move.from_square == square]
        
    def make_move(self, from_square, to_square):
        promotion_rank = 7 if self.board.turn == chess.WHITE else 0
        piece = self.board.piece_at(from_square)

        promotion_piece_type = None

        if piece and piece.piece_type == chess.PAWN and (chess.square_rank(to_square) == promotion_rank):
         #   self.handle_pawn_promotion(to_square)       promotion_piece_type = self.board.piece_at(to_square).piece_type if self.board.piece_at(to_square) else None

            dialog = self.ui.promotion_dialog
            if dialog.exec():
                promotion_piece_type = dialog.get_piece_type()

            if promotion_piece_type is None:
                promotion_piece_type = chess.QUEEN

            move = chess.Move(from_square, to_square, promotion=promotion_piece_type)
        else:
            move = chess.Move(from_square, to_square)

        if move in self.board.legal_moves:
            self.board.push(move)
            self.selected_square = None
            self.update_ui()

            if self.board.is_game_over():
                print("Draw bug")
                self.game_over = True
                self.show_game_over_message()
            else:
                QTimer.singleShot(50, self.check_and_make_ai_move)
            return True
        return False
    
 #   def handle_pawn_promotion(self, square):
        dialog = self.ui.promotion_dialog
        #if dialog.exec() == QDialog.accepted:
        if dialog.exec():
            piece_type = dialog.get_piece_type()
            if piece_type:
                self.board.set_piece_at(square, chess.Piece(piece_type, self.board.piece_at(square).color))
                self.update_ui()
        
    def check_and_make_ai_move(self):
        if not self.board.turn == self.ai.color or self.game_over:
            return
            
        ai_move = self.ai.select_best_move(self.board)
        if ai_move:
            self.board.push(ai_move)
            self.update_ui()
            
            if self.board.is_game_over():
                self.game_over = True
                self.show_game_over_message()
                
    def show_game_over_message(self):
        result = "Draw!"
        if self.board.is_checkmate():
            result = "Black wins!" if self.board.turn == chess.WHITE else "White wins!"
        elif self.board.is_stalemate():
            result = "Stalemate!"
            
        if self.ui:
            QMessageBox.information(self.ui, "Game Over", result)
            
    def get_game_state(self):
        if self.board.is_checkmate():
            return "Checkmate! " + ("Black" if self.board.turn == chess.WHITE else "White") + " wins!"
        if self.board.is_stalemate():
            return "Stalemate!"
        if self.board.is_insufficient_material():
            return "Draw - Insufficient material!"
        if self.board.is_check():
            return "Check!"
        return ""
        
    def flip_board(self):
        self.board_flipped = not self.board_flipped
        self.update_ui()
        
    def reset_game(self):
        self.board.reset()
        self.selected_square = None
        self.game_over = False
        self.update_ui()
        
    def change_difficulty(self, index):
        self.ai = ChessAI(depth=index + 3, ai_color=chess.BLACK)
        
    def start_game(self):
        if not self.ui:
            return

        #self.board.set_fen("8/8/PP6/8/7k/8/8/4K3 w KQkq - 0 1")

        self.board.reset()
        self.selected_square = None
        self.game_over = False
        
        selected_side = self.ui.side_combo.currentText()
        is_player_white = selected_side == "White"
        
        self.board_flipped = not is_player_white
        
        self.ai = ChessAI(
            depth=self.ui.difficulty_combo.currentIndex() + 1,
            ai_color=chess.BLACK if is_player_white else chess.WHITE
        )
        
        self.update_ui()
        
        if not is_player_white:
            self.check_and_make_ai_move()

    def remove_timer(self):
        if hasattr(self, 'timer'):
            self.timer.stop()
            self.timer.deleteLater()

    def undo_move(self):
        if len(self.board.move_stack) > 0:
            self.board.pop()
            self.selected_square = None
            self.update_ui()
            return True
        return False

    def save_game(self):
        print("Save game functionality not implemented yet")
        
    def load_game(self):
        print("Load game functionality not implemented yet")
