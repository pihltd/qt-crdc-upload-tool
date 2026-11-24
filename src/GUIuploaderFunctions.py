# Various funcions
from datetime import datetime
from GUIUploaderFunctionalClasses import QtLogHandler
import logging
import time
import os

TIMESTAMP_FORMAT = '%Y-%m-%dT%H%M%S'

'''
# The logger
APP_NAME = 'APP_NAME'
LOG_PREFIX = 'BENTO_LOG_FILE_PREFIX'
FILE_HANDLER = "file-handler"
app_name = os.environ.get(APP_NAME, '-')
logmachine = QtLogHandler()
formatter = logging.Formatter(f'<14>1 %(asctime)s.%(msecs)03dZ - {app_name} %(process)d - - %(levelname)s: (%(name)s) %(message)s',"%Y-%m-%dT%H:%M:%S")
formatter.converter = time.gmtime
logmachine.setFormatter(formatter)
logmachine.log_received.connect(self.logDisplay.appendPlainText)

# File log
log_folder = os.environ.get('BENTO_LOG_FOLDER', 'tmp')
if not os.path.isdir(log_folder):
    os.makedirs(log_folder, exist_ok=True)
log_file_prefix = os.environ.get(LOG_PREFIX, 'bento')
log_file = os.path.join(log_folder, f'{log_file_prefix}-{get_time_stamp()}.log')
file_handler = logging.FileHandler(log_file)
file_handler.name = FILE_HANDLER
file_handler.setFormatter(formatter)

logger = logging.getLogger('GUIFileUpload')
logger.setLevel(logging.DEBUG)
if not logger.handlers:
    logger.addHandler(logmachine)
    logger.addHandler(file_handler)
'''


def get_time_stamp():
    return datetime.now().strftime(TIMESTAMP_FORMAT)
    
    
def buildLogger(self):
    #Logging setup
    APP_NAME = 'APP_NAME'
    LOG_PREFIX = 'BENTO_LOG_FILE_PREFIX'
    FILE_HANDLER = "file-handler"
    app_name = os.environ.get(APP_NAME, '-')
    logmachine = QtLogHandler()
    formatter = logging.Formatter(f'<14>1 %(asctime)s.%(msecs)03dZ - {app_name} %(process)d - - %(levelname)s: (%(name)s) %(message)s',"%Y-%m-%dT%H:%M:%S")
    formatter.converter = time.gmtime
    logmachine.setFormatter(formatter)
    logmachine.log_received.connect(self.logDisplay.appendPlainText)
    
    # File log
    log_folder = os.environ.get('BENTO_LOG_FOLDER', 'tmp')
    if not os.path.isdir(log_folder):
        os.makedirs(log_folder, exist_ok=True)
    log_file_prefix = os.environ.get(LOG_PREFIX, 'bento')
    log_file = os.path.join(log_folder, f'{log_file_prefix}-{get_time_stamp()}.log')
    file_handler = logging.FileHandler(log_file)
    file_handler.name = FILE_HANDLER
    file_handler.setFormatter(formatter)
    
    logger = logging.getLogger('GUIFileUpload')
    logger.setLevel(logging.DEBUG)
    if not logger.handlers:
        logger.addHandler(self.logmachine)
        logger.addHandler(self.file_handler)
    
    return logger
