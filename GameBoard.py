import chess
import chess.svg

from ChessAI import *
from PyQt6.QtWidgets import QWidget, QLabel, QMessageBox, QComboBox, QVBoxLayout, QPushButton, QFrame, QTextEdit
from PyQt6.QtSvgWidgets import QSvgWidget
from PyQt6.QtGui import QShortcut, QKeySequence
from PyQt6.QtCore import Qt, QTimer

class GameBoard(QWidget):

    def __init__(self):
        super().__init__() 

        self.setWindowTitle("Chess")
        self.setGeometry(0, 0, 1000, 1000)
        
        
        self.FENLabel = QLabel(self)

        self.setupBoard()
        self.setupUI()

        self.pieceToMove = [None, None] 
        self.starting_color = self.startingSide() 
        self.board = self.startingFEN() 
        self.lastMove = None 
        self.possibleMoves = [] 
        self.redoStack = [] 

        self.difficulty = 3
        self.aiColor = chess.BLACK if not self.starting_color else chess.WHITE
        self.ai = ChessAI(self.difficulty, self.aiColor)
        self.isAIEnabled = True
        
        self.evaluationBarContainer = QFrame(self)
        self.evaluationBarContainer.setGeometry(720, 200, 200, 20)
        self.evaluationBarContainer.setFrameShape(QFrame.Shape.StyledPanel)
        self.evaluationBarContainer.setStyleSheet("background-color: gray;")

        self.blackBar = QFrame(self.evaluationBarContainer)
        self.blackBar.setStyleSheet("background-color: white;")
        self.blackBar.setGeometry(0, 0, 100, 20) 

        self.whiteBar = QFrame(self.evaluationBarContainer)
        self.whiteBar.setStyleSheet("background-color: black;")
        self.whiteBar.setGeometry(100, 0, 100, 20)
        
        self.updateEvaluationBar()
        
        self.checkAndMakeAIMove()
        
        self.drawBoard() 

    def setupBoard(self):
        self.widgetSvg = QSvgWidget(parent=self)
        self.widgetSvg.setGeometry(10, 10, 700, 700)

        self.boardSize = min(self.widgetSvg.width(), self.widgetSvg.height())
        self.coordinates = True 
        self.margin = 0.05 * self.boardSize if self.coordinates else 0
        self.squareSize = (self.boardSize - 2 * self.margin) / 8.0
        
    def setupUI(self):
        layout = QVBoxLayout(self)
        
        
        
        self.turnLabel = QLabel("Turn: ", parent=self)
        self.turnLabel.setGeometry(720, 10, 200, 30)
        
        self.FENLabel.setGeometry(100, 750, 500, 50)
        self.FENLabel.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        self.difficultyComboBox = QComboBox(self)
        self.difficultyComboBox.addItems(["Easy", "Medium", "Hard"])
        self.difficultyComboBox.setGeometry(715, 10, 100,  80)
        self.difficultyComboBox.currentIndexChanged.connect(self.changeDifficulty)

        self.sideComboBox = QComboBox(self)
        self.sideComboBox.addItems(["White", "Black"]) 
        self.sideComboBox.setGeometry(715, 100, 100, 30)
        
        self.startButton = QPushButton("Start Game", self)
        self.startButton.setGeometry(715, 150, 100, 30) 
        self.startButton.clicked.connect(self.startGame) 

        self.shortcuts()
        
    def update_move_history(move_list_widget, board):
        move_list_widget.clear()
        move_history = list(board.move_stack)
        for i, move in enumerate(move_history):
            move_text = board.san(move)
            move_list_widget.addItem(f"{i // 2 + 1}. {move_text}")
        
    def updateEvaluationBar(self):
        eval_percentage = self.ai.get_evaluation_percentage(self.board)

        player_color = self.aiColor

        if player_color == 'white':
            if eval_percentage >= 1.0:  
                eval_percentage = 1.0 
            elif eval_percentage <= -1.0:
                eval_percentage = -1.0
            else:
                eval_percentage = (eval_percentage + 1) / 2  
        else:
            if eval_percentage <= -1.0:
                eval_percentage = -1.0 
            elif eval_percentage >= 1.0:
                eval_percentage = 1.0  
            else:
                eval_percentage = (eval_percentage + 1) / 2 

        total_length = 200 
        white_length = int((eval_percentage) * total_length)  
        black_length = total_length - white_length

        self.blackBar.setGeometry(0, 0, black_length, 20)
        self.whiteBar.setGeometry(black_length, 0, white_length, 20)

    def new_method(self):
        player_color = self.aiColor
        return player_color

    def startGame(self):
        selected_side = self.sideComboBox.currentText()
        self.starting_color = True if selected_side == "Black" else False 

        self.board = chess.Board() 
        self.difficulty = self.difficultyComboBox.currentIndex() + 1
        self.aiColor = chess.BLACK if not self.starting_color else chess.WHITE  
        self.ai = ChessAI(self.difficulty, self.aiColor)  
        self.isAIEnabled = True  
        self.drawBoard()  

    def changeDifficulty(self, index):
        if index == 0:
            self.difficulty = 3
        elif index == 1:
            self.difficulty = 4
        elif index == 2:
            self.difficulty = 5
            
        self.ai = ChessAI(self.difficulty, self.aiColor)

    def startingSide(self):
        starting_color = "W"
        return True if starting_color and starting_color[0].lower() == "b" else False
        
    def startingFEN(self):
        FEN = "FEN"

        try:
            return chess.Board(FEN)
        except:
            return chess.Board()

    def drawBoard(self):
        self.chessboardSvg = chess.svg.board(self.board, 
            lastmove=self.lastMove,
            squares = self.possibleMoves,
            flipped = self.starting_color
        ).encode("UTF-8")
        
        self.widgetSvg.load(self.chessboardSvg)

        self.updateTurnLabel()
    #    self.updateFENLabel()
        self.checkGameEnd()
        self.updateEvaluationBar()

    def updateTurnLabel(self):
        turn_text = "Turn: " + ("Black" if self.board.turn == chess.BLACK else "White")
        self.turnLabel.setText(turn_text)
    """
    def updateFENLabel(self):
        FEN_text = "FEN:\n\n" + self.board.fen()
        self.FENLabel.setText(FEN_text)
    """
    def checkGameEnd(self):
        if self.board.is_checkmate():
            winner = "Black" if self.board.turn == chess.WHITE else "White"
            self.turnLabel.setText("Game Over ... " + f"Checkmate!\n{winner} wins.")
        elif self.board.is_stalemate():
            self.turnLabel.setText("Game Over ... " + "Stalemate!\nThe game is a draw.")
        elif self.board.is_insufficient_material():
            self.turnLabel.setText("Game Over!" + "\nDraw due to insufficient material.")
        elif self.board.is_fifty_moves():
            self.turnLabel.setText("Game Over!" + "\nDraw due to 50-move rule.")
        elif self.board.is_fivefold_repetition():
            self.turnLabel.setText("Game Over!" + "\nDraw due to fivefold repetition.")
        elif self.board.is_variant_draw():
            self.turnLabel.setText("Game Over!" + "\nDraw due to variant-specific reason.")

    def pawnPromotion(self):
        dialog = QMessageBox(self)
        dialog.setWindowTitle("Pawn Promotion")
        dialog.setText("Choose piece for promotion: ")

        queenButton = dialog.addButton("Queen", QMessageBox.ButtonRole.YesRole)
        rookButton = dialog.addButton("Rook", QMessageBox.ButtonRole.YesRole)
        bishopButton = dialog.addButton("Bishop", QMessageBox.ButtonRole.YesRole)
        knightButton = dialog.addButton("Knight", QMessageBox.ButtonRole.YesRole)

        dialog.exec()

        if dialog.clickedButton() == queenButton:
            return chess.QUEEN
        elif dialog.clickedButton() == rookButton:
            return chess.ROOK
        elif dialog.clickedButton() == bishopButton:
            return chess.BISHOP
        elif dialog.clickedButton() == knightButton:
            return chess.KNIGHT
        else:
            return chess.QUEEN 
    
    def shortcuts(self):
        self.shortcut_close = QShortcut(QKeySequence('Ctrl+W'), self)
        self.shortcut_close.activated.connect(self.close)

        self.shortcut_minimize = QShortcut(QKeySequence('Ctrl+M'), self)
        self.shortcut_minimize.activated.connect(self.showMinimized)

        self.shortcut_undo = QShortcut(QKeySequence('Ctrl+Z'), self)
        self.shortcut_undo.activated.connect(self.undoMove)

        self.shortcut_redo = QShortcut(QKeySequence('Ctrl+Y'), self)
        self.shortcut_redo.activated.connect(self.redoMove)
        
        self.shourtcut_start = QShortcut(QKeySequence('Ctrl+S'), self)
        self.shourtcut_start.activated.connect(self.startGame)

    def mousePressEvent(self, e):
        pos = e.position()
        x, y = pos.x(), pos.y()
        
        if e.button() == Qt.MouseButton.LeftButton and x <= self.boardSize and y <= self.boardSize:
            if self.starting_color: 
                file = 7 - int((x - self.margin) / self.squareSize)
                rank = int((y - self.margin) / self.squareSize)
            else:
                file = int((x - self.margin) / self.squareSize)
                rank = 7 - int((y - self.margin) / self.squareSize)
            if file < 0 or file > 7 or rank < 0 or rank > 7:
                return

            square = chess.square(file, rank)
            coordinates = "{}{}".format(chr(file + 97), str(rank + 1))
            
            if self.pieceToMove[1] is not None:
                if self.pieceToMove[1] != coordinates:
                    
                   
                    
                    move = chess.Move.from_uci(f"{self.pieceToMove[1]}{coordinates}")
                   # piece = self.board.piece_at(move.from_square)
                    print(self.board)
                    print("Move:", move)
                  #  print("Piece:", piece)
                    print("------------------")
                    
                   # if piece.piece_type == chess.PAWN and (move.to_square >= chess.A8 or move.to_square <= chess.H1):
                    if (self.board.piece_at(move.from_square).piece_type == chess.PAWN and (move.to_square >= chess.A8 or move.to_square <= chess.H1)):  
                        promotion_choice = self.pawnPromotion()
                        move = chess.Move(move.from_square, move.to_square, promotion=promotion_choice)

                    if move in self.board.legal_moves:
                        self.board.push(move)
                        self.lastMove = move 
                        self.possibleMoves = []
                        self.redoStack = []
                    else:
                        self.possibleMoves = [move.to_square for move in self.board.legal_moves if move.from_square == square]
                else:
                    self.possibleMoves = []
                self.pieceToMove = [None, None]
            else:
                piece = self.board.piece_at(square)
                if piece:
                    self.pieceToMove = [piece, f"{chr(file + 97)}{str(rank + 1)}"]
                    self.possibleMoves = [move.to_square for move in self.board.legal_moves if move.from_square == square]
                else:
                    self.possibleMoves = []

            self.drawBoard()
            self.checkAndMakeAIMove()

    def undoMove(self):
        if len(self.board.move_stack) > 0:
            self.redoStack.append(self.board.pop())
            self.lastMove = self.board.peek() if len(self.board.move_stack) > 0 else None
            self.possibleMoves = []
            self.pieceToMove = [None, None]
            self.drawBoard()
    
    def redoMove(self):
        if len(self.redoStack) > 0:
            move = self.redoStack.pop()
            self.board.push(move)
            self.lastMove = move
            self.possibleMoves = []
            self.pieceToMove = [None, None]
            self.drawBoard()

    def checkAndMakeAIMove(self):
        if self.isAIEnabled and self.board.turn == self.aiColor:
            QTimer.singleShot(100, self.makeAIMove) 

    def makeAIMove(self):
        if self.isAIEnabled and self.board.turn == self.aiColor:
            best_move = self.ai.select_best_move(self.board)
            if best_move:
                self.board.push(best_move)
                self.drawBoard()