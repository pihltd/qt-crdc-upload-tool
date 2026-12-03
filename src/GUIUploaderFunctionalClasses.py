# This should be various classes that provide functionaltiy, not layout
import logging
from logging.config import fileConfig
from PyQt6.QtCore import QObject, pyqtSignal, QRunnable
from PyQt6.QtWidgets import QPlainTextEdit


#Define a class to emit log files across all threads
class logSignalEmitter(QObject):
    theLog = pyqtSignal(str)
    
#Log handler for QTWidget
class qtWidgetLogHandler(logging.Handler):
    def __init__(self, widget:QPlainTextEdit):
        super().__init__()
        self.widget = widget
        self.emitter = logSignalEmitter()
        self.emitter.theLog.connect(self.widget.appendPlainText)
    
    def emit(self, record):
        msg = self.format(record)
        self.emitter.theLog.emit(msg)


# Classes for progress bar

# Class for the progress signal
class ProgressSignals(QObject):
    progress = pyqtSignal(int)
    

# Class for the runner that will update progress
# https://www.pythonguis.com/faq/updating-progressbar-from-qrunner/
class JobRunner(QRunnable):
    def __init__(self):
        super().__init__()
        self.signals = ProgressSignals()
        
    def run(self, filesize):
        # Not entirely sure how to use this.
        self.signals.progress.emit(filesize)