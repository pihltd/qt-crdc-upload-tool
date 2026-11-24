# Total uploader re-do.  Not constrained by the original, but may use some of that code
from PyQt6.QtWidgets import QApplication, QMainWindow
from GUIUploaderClass import GuiUploader, fileDialog, guiLogger
from GUIUploaderFunctionalClasses import QtLogHandler, crossStreamLogger, crossLogger
#from GUIuploaderFunctions import get_time_stamp, buildLogger
#from GUIuploaderFunctions import logger

import logging
import os
import time


class MainWindow(QMainWindow, GuiUploader):
    def __init__(self):
        super().__init__()
        self.resize(640,500)
        self.setWindowTitle("CRDC Data File Uploader")
        self.windowSetup(self)
        self.configFile = None
        #self.s3_manifest_url = None
        self.startpath = r"C:\Users\pihltd\Documents\VMShare\ICDC\COTC030"
        
        #logging
        crossStreamLogger.stdout().log_received.connect(self.logDisplay.insertPlainText)
        crossStreamLogger.stderr().log_received.connect(self.logDisplay.insertPlainText)
        self.logger = crossLogger('GUI Upload Tool')

        # Get the logger
        #self.logger = buildLogger(self)
        #self.logger = guiLogger()
        
        #Test log message
        self.logger.info("System up and running")

    def launchFileDialog(self, startpath):
        print(f"Launch File Dialog")
        self.logger.info(f"Starting dir for config file: {self.startpath}")
        configFileDialog= fileDialog(startdir=self.startpath)
        self.configFile = configFileDialog.configfile
        self.logger.info(f"Selected file: {self.configFile}")

        
    def fileUploadKickoff():
        print(f"File Upload Kickoff")

if __name__ == '__main__':
   
    app = QApplication([])
    daGUI = MainWindow()
    daGUI.show()
    app.exec()