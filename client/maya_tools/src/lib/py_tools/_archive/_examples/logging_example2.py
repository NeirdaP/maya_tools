from smks_core.src.smks_utils.logging import LOGGER

logger = LOGGER.getLogger('simple_example')

logger.setLevel(LOGGER.DEBUG)



ch = LOGGER.StreamHandler()

ch.setLevel(LOGGER.DEBUG)



# create formatter

formatter = LOGGER.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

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