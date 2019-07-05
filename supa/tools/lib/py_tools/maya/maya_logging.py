import sys
import logging
import maya.utils

HANDLER = None
NAME = 'Simonk'


def INFO():
    return logging.INFO


def DEBUG():
    return logging.DEBUG


# def reset():
#     logging.getLogger('Simonk').handlers = []
#     reload(maya_logging)


def set(level=logging.INFO):
    logger = logging.getLogger()
    logger.setLevel(level)
    global HANDLER

    if not HANDLER:
        logging.getLogger('').handlers = []
        HANDLER = maya.utils.MayaGuiLogHandler()
        # HANDLER = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '%(filename)s.%(funcName)s() %(lineno)d [%(levelname)s] : '
            '%(message)s')
        HANDLER.setFormatter(formatter)
        logger.addHandler(HANDLER)

    level_dict = {
        logging.INFO: 'INFO',
        logging.DEBUG: 'DEBUG',
        logging.WARNING: 'WARNING',
        logging.ERROR: 'ERROR',
        logging.CRITICAL: 'CRITICAL',
    }

    logging.info(
        'Logging Level is set to: {}'.format(
            level_dict.get(logger.getEffectiveLevel())))
    # logging.debug('in ON')
    # logging.warning('in ON')
    # logging.error('in ON')
    # logging.critical('in ON')
    return logger
