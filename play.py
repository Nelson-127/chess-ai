import sys
from GameBoard import *
from PyQt6.QtWidgets import QApplication


def main():
    app = QApplication([])
    window = GameBoard() 
    window.show()
    app.processEvents() 
    sys.exit(app.exec()) 


if __name__ == "__main__":
    main()
