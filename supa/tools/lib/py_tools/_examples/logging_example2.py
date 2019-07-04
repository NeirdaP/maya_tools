import logging



logger = logging.getLogger('simple_example')

logger.setLevel(logging.DEBUG)



ch = logging.StreamHandler()

ch.setLevel(logging.DEBUG)



# create formatter

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

ch.setFormatter(formatter)

logger.addHandler(ch)



# prevent logging from bubbling up to maya's logger

logger.propagate=0



# 'application' code

logger.debug('debug message')

logger.info('info message')

logger.warn('warn message')

logger.error('error message')

logger.critical('critical message')