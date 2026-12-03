#
# This file should be nothing but the graphical Class components of the tool.
#

from PyQt6.QtWidgets import QApplication,  QMainWindow,  QVBoxLayout, QHBoxLayout, QWidget, QLabel, QPushButton, QFileDialog, QListWidget, QTextEdit, QProgressBar, QPlainTextEdit
#from PyQt6.QtCore import QSize
from PyQt6.QtGui import QTextCursor

#from upload_config import Config
#from common.progress_bar import ProgressCallback

import logging
#from GUIUploaderFunctionalClasses import qtWidgetLogHandler
from GUIuploaderFunctions import get_time_stamp, get_logger
from GUIProgressBar import GuiProgress

import os
from pathlib import Path
#from common.constants import UPLOAD_TYPE, UPLOAD_TYPES, FILE_NAME_DEFAULT, FILE_SIZE_DEFAULT, MD5_DEFAULT, \
#    API_URL, TOKEN, SUBMISSION_ID, FILE_DIR, FILE_MD5_FIELD, PRE_MANIFEST, FILE_NAME_FIELD, FILE_SIZE_FIELD, RETRIES, OVERWRITE, \
#    DRY_RUN, TYPE_FILE, FILE_ID_FIELD, OMIT_DCF_PREFIX, S3_START, FROM_S3, HEARTBEAT_INTERVAL_CONFIG, CLI_VERSION, ARCHIVE_MANIFEST
    
#class UploadProgressBar(QProgressBar):
#    def __init__(self):
#        super().__init__()
#        self.prog_bar = QProgressBar(self)
#        self.prog_bar.setGeometry(50, 100, 250, 30)
#        self.prog_bar.setValue(0)
#        #pc = ProgressCallback()
#        #self.bytes_transferred = pc.bytes_transferred
#        
#    def update(self, updatevalue):
#        currentvalue = self.prog_bar.value()
#        self.prog_bar.setValue(currentvalue+updatevalue)
#        
#    def reset(self):
#        self.prog_bar.setValue(0)

class fileDialog():
    def __init__(self, startdir):
        super().__init__()
        #logger = logging.getLogger('GUIUPLOADER')
        logger = get_logger('GUIUPLOADER')
        logger.info("In file dialog function")
        self.filedialog = QFileDialog()
        self.filedialog.setFileMode(QFileDialog.FileMode.ExistingFiles)
        self.filedialog.setViewMode(QFileDialog.ViewMode.Detail)
        self.filedialog.setDirectory(os.path.expanduser(startdir))
        #self.configfile = None
        
        if self.filedialog.exec():
            fileNames = self.filedialog.selectedFiles()
            self.configfile = str(Path(fileNames[0]))
            
'''
class StdOutRedirector():
    #https://medium.com/@nugroho.wijatmiko/real-time-logging-with-pyqt6-78410e67860c
    def __init__(self, text_widget):
        self.textwidget = text_widget
        
    def write(self, msg):
        self.textwidget.moveCursor(QTextCursor.MoveOperation.End)
        self.textwidget.insertPlainText(msg)
        self.textwidget.moveCursor(QTextCursor.MoveOperation.End)
        
    def flush(self):
        pass
'''


class GuiUploader(object):
    def windowSetup(self, MainWindow):      
        self.configFile = None
        self.cliBinary = None
        self.buttoncolor = "#004F91" 
        #
        #  Layouts
        #
        
        mainLayout = QVBoxLayout()
        step1Layout = QVBoxLayout()
        step2Layout = QVBoxLayout()
        step4Layout = QVBoxLayout()
        infolayout = QVBoxLayout()
        launchCloseLayout = QHBoxLayout()
        progresslayout = QVBoxLayout()
        configDisplayLayout = QVBoxLayout()
        
        # Step 1 Section - Instructions to get a configuration file from the Submission Portal
        self.step1label = QLabel("Step 1: Download a configuration file")
        self.step1explained = QLabel("Go to the Submission Portal and click on the 'Download Configuration File' button.  Supply the requested information and a configuration file will be downloaded to your computer")
        self.step1explained.setWordWrap(True)
        
        step1Layout.addWidget(self.step1label)
        step1Layout.addWidget(self.step1explained)
        step1Layout.addWidget(QLabel("--------------------------------"))
        
        step1widget = QWidget()
        step1widget.setLayout(step1Layout)
        
        # Step 2 section - Select the upload configuration file
        self.step2label = QLabel("Step 2: Select the configuration file")
        self.step2explained = QLabel("Clicke on the 'Select configuration file' button and select the configuration file downloaded in Step 1")
        self.step2explained.setWordWrap(True)
        self.fileDialogButton = QPushButton("Select configuration file")
        #self.fileDialogButton.setStyleSheet("background-color:#47AEFF")
        self.fileDialogButton.setStyleSheet("QPushButton { background-color:#47AEFF}" "QPushButton:pressed { background-color: red}")
        self.fileDialogButton.clicked.connect(self.launchFileDialog)
        
        step2Layout.addWidget(self.step2label)
        step2Layout.addWidget(self.step2explained)
        step2Layout.addWidget(self.fileDialogButton)
        step2Layout.addWidget(QLabel("--------------------------------"))

        step2widget = QWidget()
        step2widget.setLayout(step2Layout)
        
        
        #Step 3 Section - Display the configuration file information
        self.step3label = QLabel("Step 3: Review")
        self.step3explained = QLabel("Review the information below.  If correct, proceed to step 4, if not, go back to Step 2 and upload a corrected configuration file.")
        self.step3explained.setWordWrap(True)
        self.configFileLabel = QLabel("Configuration file:")
        self.dataDirLabel = QLabel("Data directory:")
        self.submissionUUIDLabel = QLabel("Submission ID:")
        self.typeLabel = QLabel("Submission Type:")
        self.retriesLabel = QLabel("Number of retries:")
        self.overwriteLabel = QLabel("File overwrite status:")
        self.dryrunLabel = QLabel("Dry run status:")
        
        configDisplayLayout.addWidget(self.step3label)
        configDisplayLayout.addWidget(self.step3explained)
        configDisplayLayout.addWidget(self.configFileLabel)
        configDisplayLayout.addWidget(self.dataDirLabel)
        configDisplayLayout.addWidget(self.submissionUUIDLabel)
        configDisplayLayout.addWidget(self.typeLabel)
        configDisplayLayout.addWidget(self.retriesLabel)
        configDisplayLayout.addWidget(self.overwriteLabel)
        configDisplayLayout.addWidget(self.dryrunLabel)
        configDisplayLayout.addWidget(QLabel("--------------------------------"))
        
        configInfo = QWidget()
        configInfo.setLayout(configDisplayLayout)
        
        # Step 4 Section - Starting the download
        self.step4Label = QLabel("Step 4: Start the file upload")
        self.step4explained = QLabel("If the configuration information is correct, start the upload by clicking the 'Start File Upload' button.  NOTE: This program must remain running until all files have been uploaded to CRDC.")
        self.step4explained.setWordWrap(True)
        self.cliDialogButton = QPushButton("Start File Upload")
        self.cliDialogButton.setStyleSheet("QPushButton { background-color:#47AEFF}" "QPushButton:pressed { background-color: red}")
        self.cliDialogButton.clicked.connect(self.fileUploadKickoff)
    
        step4Layout.addWidget(self.step4Label)
        step4Layout.addWidget(self.step4explained)
        step4Layout.addWidget(self.cliDialogButton)
        step4Layout.addWidget(QLabel("--------------------------------"))
        step4Widget = QWidget()
        step4Widget.setLayout(step4Layout)
        
        # Add exit button
        self.exitButton = QPushButton("Exit")
        self.exitButton.setStyleSheet("QPushButton { background-color:#47AEFF}" "QPushButton:pressed { background-color: red}")
        self.exitButton.clicked.connect(self.close)
        launchCloseLayout.addWidget(self.exitButton)
        buttonwidget =QWidget()
        buttonwidget.setLayout((launchCloseLayout))
        
        # Add upload log display
        self.infolabel = QLabel("Uploading progress and informaiton")
        infolayout.addWidget(self.infolabel)


        self.logDisplay = QPlainTextEdit()
        self.logDisplay.setReadOnly(True)
        #self.logDisplay.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        infolayout.addWidget(self.logDisplay)
        infolayout.addWidget(QLabel("--------------------------------"))
        infowidget = QWidget()
        infowidget.setLayout(infolayout)
        
        #Upload Progress Bar
        progLabel = QLabel("File Upload Progress")
        self.prog_bar = GuiProgress(0,0)
        progresslayout.addWidget(progLabel)
        progresslayout.addWidget(self.prog_bar.progressbar)
        progresswidget = QWidget()
        progresswidget.setLayout(progresslayout)
        
        # Pull it all together, Overall window layout.
        mainWidget = QWidget()
        mainLayout.addWidget(step1widget)
        mainLayout.addWidget(step2widget)
        mainLayout.addWidget(configInfo)
        mainLayout.addWidget(step4Widget)
        mainLayout.addWidget(infowidget)
        
        mainLayout.addWidget(progresswidget)
        mainLayout.addWidget(buttonwidget)
        
        mainWidget.setLayout(mainLayout)
        
        MainWindow.setCentralWidget(mainWidget)
        



