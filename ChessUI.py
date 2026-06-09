import chess
from ChessLogic import ChessLogic
from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFrame, QLabel, QComboBox, QPushButton, QDialog
from PyQt6.QtSvgWidgets import QSvgWidget
from PyQt6.QtGui import QShortcut, QKeySequence
from PyQt6.QtCore import Qt

class ChessUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Chess Game')
        self.setGeometry(100, 100, 900, 650)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2c3e50;
            }
            QLabel {
                color: #ecf0f1;
                font-size: 14px;
                font-weight: bold;
                margin-bottom: 5px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
                min-width: 100px;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QComboBox {
                background-color: #34495e;
                color: white;
                border: none;
                padding: 5px;
                border-radius: 4px;
                min-width: 100px;
                margin: 5px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: url(down_arrow.png);
                width: 12px;
                height: 12px;
            }
            QFrame {
                background-color: #34495e;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        self.promotion_dialog = PromotionDialog(self)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QHBoxLayout(central_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        board_frame = QFrame()
        board_layout = QVBoxLayout(board_frame)
        board_layout.setContentsMargins(10, 10, 10, 10)
        
        self.widget_svg = QSvgWidget()
        self.widget_svg.setFixedSize(600, 600)
        board_layout.addWidget(self.widget_svg, alignment=Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(board_frame)
        
        control_panel = QFrame()
        control_panel.setFixedWidth(200)
        control_layout = QVBoxLayout(control_panel)
        control_layout.setSpacing(15)
        control_layout.setContentsMargins(15, 15, 15, 15)
        
        title_label = QLabel("Chess Game")
        title_label.setStyleSheet("font-size: 24px; margin-bottom: 20px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        control_layout.addWidget(title_label)
        
        difficulty_label = QLabel("Difficulty:")
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItems(["Easy", "Medium", "Hard"])
        control_layout.addWidget(difficulty_label)
        control_layout.addWidget(self.difficulty_combo)
        
        side_label = QLabel("Play as:")
        self.side_combo = QComboBox()
        self.side_combo.addItems(["White", "Black"])
        control_layout.addWidget(side_label)
        control_layout.addWidget(self.side_combo)
        
        self.start_button = QPushButton("Start Game")
        control_layout.addWidget(self.start_button)
        
        control_layout.addSpacing(20)
        
        turn_frame = QFrame()
        turn_frame.setStyleSheet("padding: 10px;")
        turn_layout = QVBoxLayout(turn_frame)
        self.turn_label = QLabel("")
        self.turn_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        turn_layout.addWidget(self.turn_label)
        control_layout.addWidget(turn_frame)
        
        shortcuts_frame = QFrame()
        shortcuts_layout = QVBoxLayout(shortcuts_frame)
        shortcuts_label = QLabel("Shortcuts:")
        shortcuts_label.setStyleSheet("margin-bottom: 10px;")
        shortcuts_layout.addWidget(shortcuts_label)
        
        shortcuts = [
            ("Ctrl+Z", "Undo"),
            ("Ctrl+R", "Reset"),
            ("Ctrl+F", "Flip Board")
        ]
        
        for key, action in shortcuts:
            shortcut_label = QLabel(f"{key}: {action}")
            shortcut_label.setStyleSheet("color: #bdc3c7; font-size: 12px;")
            shortcuts_layout.addWidget(shortcut_label)
            
        control_layout.addWidget(shortcuts_frame)
        
        control_layout.addStretch()
        
        layout.addWidget(control_panel)
        
        self.chess_logic = ChessLogic()
        self.chess_logic.set_ui(self)
        
        self.start_button.clicked.connect(self.chess_logic.start_game)
        self.difficulty_combo.currentIndexChanged.connect(self.chess_logic.change_difficulty)
        
        QShortcut(QKeySequence('Ctrl+Z'), self).activated.connect(self.chess_logic.undo_move)
        QShortcut(QKeySequence('Ctrl+R'), self).activated.connect(self.chess_logic.reset_game)
        QShortcut(QKeySequence('Ctrl+F'), self).activated.connect(self.chess_logic.flip_board)
            
    def update_board(self):
        if self.chess_logic and self.widget_svg:
            svg_data = self.chess_logic.get_board_svg()
            self.widget_svg.load(svg_data)
            self.widget_svg.update()
            
            state = self.chess_logic.get_game_state()
            turn = "Black" if self.chess_logic.board.turn == chess.BLACK else "White"
            self.turn_label.setText(state if state else f"Turn: {turn}")
            
    def mousePressEvent(self, e):
        if self.chess_logic and self.widget_svg:
            self.chess_logic.handle_mouse_press(e, self.widget_svg.geometry())

class PromotionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Promote Pawn')
        self.setGeometry(100, 100, 300, 150)

        layout = QVBoxLayout(self)

        self.piece_type = None

        self.queen_button = QPushButton('Promote to Queen', self)
        self.queen_button.clicked.connect(self.promote_to_queen)
        layout.addWidget(self.queen_button)

        self.rook_button = QPushButton('Promote to Rook', self)
        self.rook_button.clicked.connect(self.promote_to_rook)
        layout.addWidget(self.rook_button)

        self.bishop_button = QPushButton('Promote to Bishop', self)
        self.bishop_button.clicked.connect(self.promote_to_bishop)
        layout.addWidget(self.bishop_button)

        self.knight_button = QPushButton('Promote to Knight', self)
        self.knight_button.clicked.connect(self.promote_to_knight)
        layout.addWidget(self.knight_button)

    def promote_to_queen(self):
        self.piece_type = chess.QUEEN
        self.accept()

    def promote_to_rook(self):
        self.piece_type = chess.ROOK
        self.accept()

    def promote_to_bishop(self):
        self.piece_type = chess.BISHOP
        self.accept()

    def promote_to_knight(self):
        self.piece_type = chess.KNIGHT
        self.accept()

    def get_piece_type(self):
        return self.piece_type
