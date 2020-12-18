import pymel.core as pm
import logging
import sys

#  _                                  ____       _   _   _
# | |    ___   __ _  __ _  ___ _ __  / ___|  ___| |_| |_(_)_ __   __ _ ___
# | |   / _ \ / _` |/ _` |/ _ \ '__| \___ \ / _ \ __| __| | '_ \ / _` / __|
# | |__| (_) | (_| | (_| |  __/ |     ___) |  __/ |_| |_| | | | | (_| \__ \
# |_____\___/ \__, |\__, |\___|_|    |____/ \___|\__|\__|_|_| |_|\__, |___/
#             |___/ |___/                                        |___/
logger = logging.getLogger()
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)

logger.info('Start...')

#   ____                 ____            _       _
#  / ___|___  _ __ ___  / ___|  ___ _ __(_)_ __ | |_
# | |   / _ \| '__/ _ \ \___ \ / __| '__| | '_ \| __|
# | |__| (_) | | |  __/  ___) | (__| |  | | |_) | |_
#  \____\___/|_|  \___| |____/ \___|_|  |_| .__/ \__|
#                                         |_|

# Resize Character to scale 10
super_root_name = 'superROOT'
logger.info('Looking for superROOT')
if pm.objExists(super_root_name):
    super_root = pm.PyNode(super_root_name)
    super_root.globalScale.set(10)

logger.info('End.')
