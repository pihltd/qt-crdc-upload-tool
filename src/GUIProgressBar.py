from PyQt6.QtWidgets import QHBoxLayout, QWidget, QProgressBar
from PyQt6.QtCore import QObject, pyqtSignal

class GuiProgress(QObject):
    transferred = pyqtSignal(int)
    
    def __init__(self, file_size, progress):
        super().__init__()
        self.fie_size = file_size
        self.progress = progress
        self.bytes_transferred = 0
        self.progressbar = QProgressBar()
        self.progressbar.setValue(self.progress)
        self.progressbar.setGeometry(50, 100, 250, 30)
        #self.progressbar.setValue(self.progress)
        
        
    def __call__(self, bytes_transferred):
        self.bytes_transferred = self.bytes_transferred + bytes_transferred
        self.transferred.emit(self.bytes_transferred)

    #def create_gui_progress_bar():
        #progressbar = QProgressBar()
        #progressbar.setGeometry(50, 100, 250, 30)
        #progressbar.setValue()
        #progressbar.setValue(0)
        #progress_layout = QHBoxLayout()
        #progress_layout.addWidget(progressbar)
        #progresswidget = QWidget()
        #progresswidget.setLayout(progress_layout)
        #return(progresswidget)
        
    