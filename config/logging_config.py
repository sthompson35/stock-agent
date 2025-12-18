import logging
import logging.config
import logging.handlers
import sys
from pathlib import Path

from config.settings import LOG_FILE, LOG_LEVEL

# Create logs directory if it doesn't exist
Path('logs').mkdir(exist_ok=True)

# Logging configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'detailed': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S'
        },
        'simple': {
            'format': '%(levelname)s - %(message)s'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'INFO',
            'formatter': 'simple',
            'stream': sys.stdout
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'level': 'DEBUG',
            'formatter': 'detailed',
            'filename': LOG_FILE,
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5
        }
    },
    'root': {
        'level': LOG_LEVEL,
        'handlers': ['console', 'file']
    },
    'loggers': {
        'stock_agent': {
            'level': LOG_LEVEL,
            'handlers': ['console', 'file'],
            'propagate': False
        }
    }
}

def setup_logging(level: str = None):
    """Setup logging configuration

    Args:
        level: Optional logging level override (DEBUG, INFO, WARNING, ERROR)
    """
    config = LOGGING_CONFIG.copy()

    # Override log level if provided
    if level:
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR
        }
        log_level = level_map.get(level, logging.INFO)
        config['root']['level'] = log_level
        config['loggers']['stock_agent']['level'] = log_level
        config['handlers']['console']['level'] = log_level

    logging.config.dictConfig(config)

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(f'stock_agent.{name}')
