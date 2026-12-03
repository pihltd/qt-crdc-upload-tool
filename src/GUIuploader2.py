# Total uploader re-do.  Not constrained by the original, but may use some of that code
from PyQt6.QtWidgets import QApplication, QMainWindow
from GUIUploaderClass import GuiUploader, fileDialog
from GUIuploaderFunctions import  buildLogger, checkConfig, dataFileUpload

from pathlib import Path

#Original cli tool files
from upload_config import Config
from common.constants import UPLOAD_TYPE, S3_BUCKET, FILE_NAME_DEFAULT, BATCH_STATUS, DRY_RUN, \
    BATCH_BUCKET, BATCH, BATCH_ID, FILE_PREFIX, TEMP_CREDENTIAL, SUCCEEDED, ERRORS, BATCH_CREATED, BATCH_UPDATED, \
    FILE_PATH, SKIPPED, TYPE_FILE, CLI_VERSION, HEARTBEAT_INTERVAL_CONFIG, PRE_MANIFEST, FILE_ID_DEFAULT, SUBFOLDER_FILE_NAME, \
    OVERWRITE, FILE_DIR, SUBMISSION_ID, RETRIES


class MainWindow(QMainWindow, GuiUploader):
    def __init__(self):
        super().__init__()
        self.resize(640,500)
        self.setWindowTitle("CRDC Data File Uploader")
        self.windowSetup(self)
        self.configFile = None
        self.s3_manifest_url = None
        self.configs = None
        self.startpath = r"C:\Users\pihltd\Documents\VMShare\ICDC\COTC030"
        
        #Set up logging
        
        buildLogger(self)
        
       
        #Test log message
        self.logger.info("System up and running")
        
        #Progress bar?
        
        #Start uploading files
        
        
        #If this is S3 to S3, need a URL
        #self.s3_manifest_url = self.configs[PRE_MANIFEST] if self.configs.get(PRE_MANIFEST) and self.configs[PRE_MANIFEST].startswith("s3://") else None
        # Validate file or metadata
        #apiInvoker = APIInvoker(self.configs)

    def launchFileDialog(self, startpath):
        #print(f"Launch File Dialog")
        self.logger.info(f"Starting dir for config file: {self.startpath}")
        configFileDialog= fileDialog(startdir=self.startpath)
        self.configFile = configFileDialog.configfile
        self.logger.info(f"Selected file: {self.configFile}")
        
        self.config = Config(self.configFile)
        checkConfig(self)
        #self.configs = self.config.data

        
    def fileUploadKickoff(self):
        self.logger.info("Starting file upload process")
        dataFileUpload(self.config)

if __name__ == '__main__':
   
    app = QApplication([])
    daGUI = MainWindow()
    daGUI.show()
    app.exec()