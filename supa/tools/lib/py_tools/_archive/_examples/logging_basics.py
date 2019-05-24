import logging

print ('\nGetting logging basic config...')
basic_config = logging.basicConfig
print ('basic_config instance: {}'.format(basic_config))

print ('\nGetting logger...')
logger = logging.getLogger('package1.module1')
print ('logger: {}'.format(logger))

print ('\nSetting logger level...')
logger.setLevel(logging.DEBUG)
print ('logger level has been set to: {}'.format(logger.level))

logger.debug('This is a debug message')
logger.info('This is an info message')
logger.warning('This is a warning message')
logger.error('This is an error message')
logger.critical('This is a critical error message')
