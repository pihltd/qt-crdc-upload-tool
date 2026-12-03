# Various funcions
from datetime import datetime
from GUIUploaderFunctionalClasses import qtWidgetLogHandler
import logging
import os
import time

from common.constants import UPLOAD_TYPE, S3_BUCKET, FILE_NAME_DEFAULT, BATCH_STATUS, DRY_RUN, \
    BATCH_BUCKET, BATCH, BATCH_ID, FILE_PREFIX, TEMP_CREDENTIAL, SUCCEEDED, ERRORS, BATCH_CREATED, BATCH_UPDATED, \
    FILE_PATH, SKIPPED, TYPE_FILE, CLI_VERSION, HEARTBEAT_INTERVAL_CONFIG, PRE_MANIFEST, FILE_ID_DEFAULT, SUBFOLDER_FILE_NAME, \
    OVERWRITE, FILE_DIR, SUBMISSION_ID, RETRIES
from common.graphql_client import APIInvoker
from file_validator import FileValidator
from file_uploader import FileUploader
from common.upload_heart_beater import UploadHeartBeater
from process_manifest import process_manifest_file
from common.utils import dump_dict_to_tsv, get_exception_msg



TIMESTAMP_FORMAT = '%Y-%m-%dT%H%M%S'


def get_time_stamp():
    return datetime.now().strftime(TIMESTAMP_FORMAT)
    
def buildLogger(self):
    
    APP_NAME = 'APP_NAME'
    LOG_PREFIX = 'BENTO_LOG_FILE_PREFIX'
    FILE_HANDLER = "file-handler"
    app_name = os.environ.get(APP_NAME, '-')
    
    
    self.logger = logging.getLogger('GUIUPLOADER')
    self.logger.setLevel(logging.DEBUG)
    
    formatter = logging.Formatter(f'<14>1 %(asctime)s.%(msecs)03dZ - {app_name} %(process)d - - %(levelname)s: (%(name)s) %(message)s',"%Y-%m-%dT%H:%M:%S")
    formatter.converter = time.gmtime
    
    #File log handler
    log_folder = os.environ.get('BENTO_LOG_FOLDER', 'tmp')
    if not os.path.isdir(log_folder):
        os.makedirs(log_folder, exist_ok=True)
    log_file_prefix = os.environ.get(LOG_PREFIX, 'bento')
    log_file = os.path.join(log_folder, f'{log_file_prefix}-{get_time_stamp()}.log')
    
    file_handler = logging.FileHandler(log_file)
    file_handler.name = FILE_HANDLER
    file_handler.setFormatter(formatter)
    self.logger.addHandler(file_handler)
    
    
    #QT Wideget handler
    widget_handler = qtWidgetLogHandler(self.logDisplay)
    widget_handler.setFormatter(formatter)
    self.logger.addHandler(widget_handler)
    

def get_logger(name):
    log = logging.getLogger(name)
    #log_level = os.environ.get(LOG_ENV_VAR, DEFAULT_LOG_LEVEL)
    #log.setLevel(log_level)
    return log


def checkConfig(self):
    # Safety check
    logger = get_logger('GUIUPLOADER')
    result, msg = self.config.check_version()
    if result == 0:
        self.logger.warning(msg)
    elif result == -1:
        self.logger.error(msg)
    else:
        self.logger.info(msg)
    if not self.config.validate():
            self.logger.error("Failed to upload files: missing required valid parameter(s)!")
            self.logger.info("Failed to upload files: invalid parameter(s)!  Please check log file in tmp folder for details.")
    self.s3_manifest_url = self.config.data[PRE_MANIFEST] if self.config.data.get(PRE_MANIFEST) and self.config.data[PRE_MANIFEST].startswith("s3://") else None
    self.configFileLabel.setText(f"Configuration file: {self.configFile}")
    logger.info(f"Configuration file: {self.configFile}")
    self.dataDirLabel.setText(f"Data directory: {self.config.data[FILE_DIR]}")
    logger.info(f"Data directory: {self.config.data[FILE_DIR]}")
    self.submissionUUIDLabel.setText(f"Submission UUID: {self.config.data[SUBMISSION_ID]}")
    logger.info(f"Submission UUID: {self.config.data[SUBMISSION_ID]}")
    self.typeLabel.setText(f"Submission Type: {self.config.data[UPLOAD_TYPE]}")
    logger.info(f"Submission Type: {self.config.data[UPLOAD_TYPE]}")
    self.retriesLabel.setText(f"Number of retries: {self.config.data[RETRIES]}")
    logger.info(f"Number of retries: {self.config.data[RETRIES]}")
    self.overwriteLabel.setText(f"File overwrite status: {self.config.data[OVERWRITE]}")
    logger.info(f"File overwrite status: {self.config.data[OVERWRITE]}")
    self.dryrunLabel.setText(f"Dry run status: {self.config.data[DRY_RUN]}")
    logger.info(f"Dry run status: {self.config.data[DRY_RUN]}")
    

def dataFileUpload(configobj):
    configs = configobj.data
    logger = get_logger('GUIUPLOADER')
    #If this is S3 to S3, need a URL
    s3_manifest_url = configs[PRE_MANIFEST] if configs.get(PRE_MANIFEST) and configs[PRE_MANIFEST].startswith("s3://") else None
    # Validate file or metadata
    apiInvoker = APIInvoker(configs)
    result, data_file_config = apiInvoker.get_data_file_config(configs["submission"])
    logger.info(f"Result from apiInvoker: {result}")
    logger.info(f"Data File Config from apiInvoker: {data_file_config}")
    if not result or not data_file_config:
            logger.error("Failed to upload files: can't get data file config!")
            logger.info("Failed to upload files: can't get data file config! Please check log file in tmp folder for details.")
    if not configobj.validate_file_config(data_file_config):
        logger.error("Failed to upload files: invalid file config!")
        logger.info("Failed to upload files: invalid file config! Please check log file in tmp folder for details.")
    validator = FileValidator(configs)
    if not validator.validate():
        logger.error("Failed to upload files: found invalid file(s)!")
        logger.info("Failed to upload files: found invalid file(s)!  Please check log file in tmp folder for details.")
    file_list = validator.fileList
    archive_files_info = validator.archive_files_info
    logger.info(f"File List: {file_list}")
    logger.info(f"Archive Files Info: {archive_files_info}")
    if configs.get(DRY_RUN, False) and configs[DRY_RUN] == True:
        logger.info("File validations are completed in dry run mode.")
    if validator.invalid_count == 0:
        #step 3: create a batch
        file_array = [ item[SUBFOLDER_FILE_NAME] if item.get(SUBFOLDER_FILE_NAME) else item.get(FILE_NAME_DEFAULT) for item in file_list]
        newBatch = None
        if apiInvoker.create_batch(file_array):
            newBatch = apiInvoker.new_batch
            if not newBatch.get(BATCH_BUCKET) or not newBatch[FILE_PREFIX] or not newBatch.get(BATCH_ID):
                logger.error("Failed to upload files: can't create new batch!")
                logger.info("Failed to upload files: can't create new batch! Please check log file in tmp folder for details.")
            configs[S3_BUCKET] = newBatch.get(BATCH_BUCKET)
            configs[FILE_PREFIX] = newBatch[FILE_PREFIX]
            configs[BATCH_ID] = newBatch.get(BATCH_ID)
            configs[BATCH] = newBatch
            logger.info(f"New batch is created: {configs[BATCH_ID]} at {newBatch[BATCH_CREATED]}")
        else:
            logger.error("Failed to upload files: can't create new batch!")
            logger.info("Failed to upload files: can't create new batch! Please check log file in tmp folder for details.")
        #step 4: get aws sts temp credential for uploading files to s3 bucket.
        if not apiInvoker.get_temp_credential():
            logger.error("Failed to upload files: can't get temp credential!")
            logger.info("Failed to upload files: can't get temp credential! Please check log file in tmp folder for details.")
            #set fileList for update batch
            file_array = [{"fileName": item[FILE_NAME_DEFAULT], "succeeded": False, "errors": ["Failed to upload files: can't get temp credential!"]} for item in file_list]
        else:
            temp_credential = apiInvoker.cred
            configs[TEMP_CREDENTIAL] = temp_credential
            #step 5: upload all files to designated s3 bucket
            loader = FileUploader(configs, file_list, validator.md5_cache, validator.md5_cache_file, archive_files_info)
            # create upload heart beater instance
            upload_heart_beater = UploadHeartBeater(configs[BATCH_ID], apiInvoker, configs[HEARTBEAT_INTERVAL_CONFIG])
            try:
                # start heart beater right before uploading files
                if upload_heart_beater:
                    upload_heart_beater.start()
                result = loader.upload()
                if not result:
                    logger.error("Failed to upload files: can't upload files to bucket!")
                    logger.info("Failed to upload files: can't upload files to bucket! Please check log file in tmp folder for details.")
                else:
                    #write filelist to tsv file and save to result dir
                    logger.info("File uploading completed!")
                    if configs[UPLOAD_TYPE] == TYPE_FILE:
                        # process manifest file
                        if not validator.has_file_id:
                            # set file id to file_list
                            for i, file_info in enumerate(newBatch["files"]):
                                file_list[i][FILE_ID_DEFAULT] = file_info.get(FILE_ID_DEFAULT)
                        process_manifest_file(logger, configs.copy(), validator.has_file_id, file_list, validator.manifest_rows, s3_manifest_url)  
                # stop heartbeat after uploading completed
                if upload_heart_beater:
                    upload_heart_beater.stop()
                    upload_heart_beater = None
            except KeyboardInterrupt:
                # stop heartbeat if interrupted
                if upload_heart_beater:
                    upload_heart_beater.stop()
                    upload_heart_beater = None
                error = 'File uploading is interrupted.'
                logger.info(error)
                for item in file_list:
                    if not item.get(SUCCEEDED, False):
                        item[ERRORS] = item[ERRORS].append(error) if item.get(ERRORS) else [error]
                        item[SUCCEEDED] = False
            finally:
                #set fileList for update batch
                file_array = [{"fileName": item[SUBFOLDER_FILE_NAME] if item.get(SUBFOLDER_FILE_NAME) else item.get(FILE_NAME_DEFAULT), "succeeded": item.get(SUCCEEDED, False), "errors": item.get(ERRORS, []), "skipped": item.get(SKIPPED, False)} for item in file_list]
                #step 6: update the batch
                if apiInvoker.update_batch(newBatch[BATCH_ID], file_array):
                    batch = apiInvoker.batch
                    logger.info(f"The batch is updated: {newBatch[BATCH_ID]} with new status: {batch[BATCH_STATUS]} at {batch[BATCH_UPDATED]} ")
                else:
                    logger.error(f"Failed to update batch, {newBatch[BATCH_ID]}!")
                    logger.info(f"Failed to update batch, {newBatch[BATCH_ID]}! Please check log file in tmp folder for details.")
    else:
        logger.error(f"Found total {validator.invalid_count} file(s) are invalid!")
    try:
        file_path = f"./tmp/upload-report-{get_time_stamp()}.tsv"
        #filter out file path in the file list
        file_list = [ {i:a[i] for i in a if i!=FILE_PATH} for a in file_list]
        dump_dict_to_tsv(file_list, file_path)
        logger.info(f"Uploading report is created at {file_path}!")
    except Exception as e:
        logger.exception(f"Failed to dump uploading report files: {get_exception_msg()}.")
        logger.info(f"Failed to dump uploading report files: {get_exception_msg()}.")