# This should be various classes that provide functionaltiy, not layout
import logging
from logging.config import fileConfig
import sys
from PyQt6.QtCore import QObject, pyqtSignal


class crossStreamLogger(QObject):
    #https://stackoverflow.com/questions/14704954/python-logging-config-that-writes-to-qt-widget
    _stdout = None
    _stderr = None
    log_received = pyqtSignal(str)
    
    def flush(self):
        pass
    
    def fileno(self):
        return -1
    
    def write(self, msg):
        if not self.signalsBlocked():
            self.log_received.emit(msg)
    def stdout():
        if not crossStreamLogger._stdout:
            crossStreamLogger._stdout = crossStreamLogger()
            sys.stdout = crossStreamLogger._stdout
        return crossStreamLogger._stdout

    def stderr():
        if not crossStreamLogger._stderr:
            crossStreamLogger._stderr = crossStreamLogger()
            sys.stderr = crossStreamLogger._stderr
        return crossStreamLogger._stderr
    
class crossLogger():
    def __init__(self, name):
        self.logger = logging.getLogger(name=name)
    
    def debug(self, msg):
        print(msg)
        self.logger.debug(msg)
    def info(self, msg):
        print(msg)
        self.logger.info(msg)
    def warning(self, msg):
        print(msg)
        self.logger.warning(msg)
    def error(self, msg):
        print(msg)
        self.logger.error(msg)
            

class QtLogHandler(QObject, logging.Handler):
    log_received = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        logging.Handler.__init__(self)
        
    def emit(self, record):
        msg = self.format(record)
        self.log_received.emit(msg)