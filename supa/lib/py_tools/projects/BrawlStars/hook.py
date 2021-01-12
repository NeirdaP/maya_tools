import maya.cmds as mc
import logging
import sys
from smks_core.pipe import path_tools, tools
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

asset = path_tools.get_scene_info('asset')
logger.info('Asset is: {}'.format(asset))
if path_tools.get_scene_info('asset_type') == 'CHARS':
    if asset == 'Bot':
        logging.info("Ignoring Character exception 'Bot'.")
    else:
        facial_exceptions = (
            'Spike',
            'Barley',
            'Tara',
            'Bull',
            'Crow',
        )
        if asset not in facial_exceptions:
            # Add scaleConstraint
            head_controller = 'head'
            face_root_list = mc.ls('face_anim_root')
            if not face_root_list:
                logger.error('No face_anim_root item could be found')
            elif len(face_root_list) > 1:
                logging.error('More than 1 face_anim_root has been found')
            else:
                face_root = face_root_list[0]
                children = mc.listRelatives(face_root, c=True)
                scale_null = mc.createNode(
                    'transform', n='face_anim_scale_null')
                mc.scaleConstraint(head_controller, scale_null)
                mc.parent(scale_null, face_root, r=True)
                mc.parent(children, scale_null)

        # Resize Character to scale 10
        super_root_name = 'superROOT'
        logger.info('Looking for {}...'.format(super_root_name))
        if not mc.objExists(super_root_name):
            logger.error('no {} item could be found'.format(super_root_name))
        else:
            logging.info('Resizing character to scale 10...')
            super_root = super_root_name
            mc.setAttr('{}.globalScale'.format(super_root), 10)

        if asset not in facial_exceptions:
            # Add locator shape to baking_proxy item
            logger.info('Looking for baking_proxy...')
            baking_proxies = mc.ls('cgfxShader_baking_proxy', type='transform')
            if not baking_proxies:
                raise RuntimeError('No baking_proxy item could be found')
            elif len(face_root_list) > 1:
                raise RuntimeError(
                    'More than 1 baking_proxy has been found ({})'.format(
                        baking_proxies))
            baking_proxy = baking_proxies[0]
            logger.info('baking_proxy: {}'.format(baking_proxy))
            logger.info('Adding locator shape to baking_proxy...')
            locator_shape = mc.createNode('locator', p=baking_proxy)

            # Update BKSN
            logger.info(
                'Updating BKSN with stickerFace locators and baking_proxy...')
            tools.add_to_BKSN([
                baking_proxy,
                'face_center_loc',
                'face_front_loc',
                'face_up_loc'])

        for side in 'LR':
            attr = '{}_upperLeg_fk.space'.format(side)
            if mc.objExists(attr):
                mc.setAttr(attr, 2)

if asset == 'Hand':
    mc.setAttr('c_position_anim.globalScale', 10)

# Remove Animation Curves
logger.info('Removing all animation curves frm the scene...')
animation.remove_all_anim_curves()

logger.info('End.')
