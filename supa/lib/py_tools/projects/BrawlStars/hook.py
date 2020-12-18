import maya.cmds as mc
import logging
import sys
from smks_core.pipe import tools
from smks_core.utils.maya import animation

#  _                                  ____       _   _   _
# | |    ___   __ _  __ _  ___ _ __  / ___|  ___| |_| |_(_)_ __   __ _ ___
# | |   / _ \ / _` |/ _` |/ _ \ '__| \___ \ / _ \ __| __| | '_ \ / _` / __|
# | |__| (_) | (_| | (_| |  __/ |     ___) |  __/ |_| |_| | | | | (_| \__ \
# |_____\___/ \__, |\__, |\___|_|    |____/ \___|\__|\__|_|_| |_|\__, |___/
#             |___/ |___/                                        |___/
logger = logging.getLogger('HOOK')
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

# Add scaleConstraint
head_controller = 'head'
face_root_list = mc.ls('face_anim_root')
if not face_root_list:
    raise RuntimeError('No face_anim_root item could be found')
elif len(face_root_list) > 1:
    raise RuntimeError('More than 1 face_anim_root has been found')
face_root = face_root_list[0]

children = mc.listRelatives(face_root, c=True)
scale_null = mc.createNode('transform', n='face_anim_scale_null')
mc.scaleConstraint(head_controller, scale_null)
mc.parent(scale_null, face_root, r=True)
mc.parent(children, scale_null)

# Resize Character to scale 10
super_root_name = 'superROOT'
logger.info('Looking for superROOT')
if mc.objExists(super_root_name):
    super_root = super_root_name
    mc.setAttr('{}.globalScale'.format(super_root), 10)

# logger.info('looking for BKSN...')
# bksn_sets = mc.ls('*BKSN*', type='objectSet')
# if not bksn_sets:
#     raise RuntimeError('No _BKSN set could be found in the scene.')
# if len(bksn_sets) > 1:
#     raise RuntimeError(
#         'More than one _BKSN set has been found in the scene ({}).'.format(
#             bksn_sets))
# mc.sets([
#     'cgfxShader_baking_proxy',
#     'face_center_loc',
#     'face_front_loc',
#     'face_up_loc'], addElement=bksn_sets[0])

tools.add_to_BKSN([
    'cgfxShader_baking_proxy',
    'face_center_loc',
    'face_front_loc',
    'face_up_loc'])

animation.remove_all_anim_curves()

logger.info('End.')
