'''Setup logging configuration for the application
'''
import logging
import logging.config
import os
from pathlib import Path
from dotenv import load_dotenv

import yaml
from cloudwatch import cloudwatch


def configure_logger() -> logging.Logger:
    '''Configure logging for the application
    '''
    logging_level = os.environ.get('LOGGING_LEVEL', 'local')
    logger_config = Path(__file__).with_name('logger_config.yml')

    # Load logging configuration file.
    if os.path.exists(logger_config):
        with open(file=logger_config, mode='rt', encoding='utf-8') as file:
            config = yaml.safe_load(file.read())

        logging.config.dictConfig(config)

    # Create logger.
    logger = logging.getLogger(logging_level)

    # Add cloudwatch handler for live server.
    if logging_level != 'local':
        handler = cloudwatch.CloudwatchHandler(
            access_id=os.environ.get('AWS_ACCESS_KEY_ID', ''),
            access_key=os.environ.get('AWS_SECRET_ACCESS_KEY', ''),
            log_group=os.environ.get('AWS_CLOUDWATCH_LOG_GROUP', 'my_log_group'),
            log_stream=os.environ.get('AWS_CLOUDWATCH_LOG_STREAM', 'my_log_stream'),
            region=os.environ.get('AWS_REGION', ''),
            )
        logger.addHandler(handler)

    return logger


# Create Logger.
load_dotenv()
app_logger = configure_logger()
