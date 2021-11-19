import os
# import sys
from smks_core.utils.python import logging_tools
import traceback
import maya.cmds

file_path = os.path.join(
    'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk',
    '__init__.py')

execfile(file_path)

# print 'sys.path:'
# for path in sys.path:
#     print path

try:
    logger = LOGGER.getLogger('HOOK')

    # logger.info('file: {}'.format(__file__))

    logger.info('Fixing hand driven key...')
    maya.cmds.keyframe(
        'L_arm_snap_RHand_curv', e=True, iub=True, r=True, o='over', tc=1,
        t=(3, 3))
    # Fixed L_Hand behavior when set to 'world' parent mode

except Exception:
    traceback.print_exc()
