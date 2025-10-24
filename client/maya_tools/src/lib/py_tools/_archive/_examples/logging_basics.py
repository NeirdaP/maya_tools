from smks_core.src.smks_utils.logging import LOGGER

print ('\nGetting logging basic config...')
basic_config = LOGGER.basicConfig
print(('basic_config instance: {}'.format(basic_config)))

print ('\nGetting logger...')
logger = LOGGER.getLogger('package1.module1')
print(('logger: {}'.format(logger)))

print ('\nSetting logger level...')
logger.setLevel(LOGGER.DEBUG)
print(('logger level has been set to: {}'.format(logger.level)))

logger.debug('This is a debug message')
logger.info('This is an info message')
logger.warning('This is a warning message')
logger.error('This is an error message')
logger.critical('This is a critical error message')
