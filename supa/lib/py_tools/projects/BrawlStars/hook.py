import maya.cmds as mc
import logging
import sys
from smks_core.pipe import path_tools, tools
from smks_core.utils.maya import animation
from supa.lib.py_tools.projects.BrawlStars import patches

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


#   ____                 ____            _       _
#  / ___|___  _ __ ___  / ___|  ___ _ __(_)_ __ | |_
# | |   / _ \| '__/ _ \ \___ \ / __| '__| | '_ \| __|
# | |__| (_) | | |  __/  ___) | (__| |  | | |_) | |_
#  \____\___/|_|  \___| |____/ \___|_|  |_| .__/ \__|
#                                         |_|
logger.info('Start...')
asset = path_tools.get_scene_info('asset')
logger.info('Asset is: {}'.format(asset))
if path_tools.get_scene_info('asset_type') == 'CHARS':
    if asset == 'Bot':
        logging.info("Ignoring Character exception 'Bot'.")
    elif asset == 'Lamp':
        logging.info("Applying lamp_patch...")
        patches.lamp_patch()
        patches.resize_character()
    else:
        facial_exceptions = (
            'Spike',
            'Barley',
            'Tara',
            'Bull',
            'Crow',
        )

        if asset not in facial_exceptions:
            logging.info("Asset is not in facial exception list...")

            # super_root_ctrl = 'superROOT'
            # face_anim_root = 'face_anim_root'
            # head_jnt = 'head_s'
            face_squash_null = 'face_squash_null'
            # head_squash_anim = 'head_squash_anim'
            # squash_sqrt = 'head_squash_inv_sqrt_md'
            # body_squash_dfm = 'body_squash'

            if mc.objExists(face_squash_null):
                # Raph code
                # # remove constraints
                # mc.delete(mc.listRelatives(
                #     face_anim_root, c=1, typ='constraint'))

                # root_children = []

                # for child in mc.listRelatives(
                #         face_anim_root, c=1, typ='transform'):
                #     mc.parent(child, w=1)
                #     root_children.append(child)

                # # match transform to head joint for scale constraint

                # mc.matchTransform(face_anim_root, head_jnt, pos=1, rot=1)

                # for child in root_children:
                #     mc.parent(child, face_anim_root)

                # # head constraint
                # mc.parentConstraint(head_jnt, face_anim_root, mo=1)

                # # match transform to head joint for scale constraint

                # squash_children = []

                # for child in mc.listRelatives(
                #         face_squash_null, c=1, typ='transform'):
                #     mc.parent(child, w=1)
                #     squash_children.append(child)

                # mc.matchTransform(face_squash_null, head_jnt, pos=1, rot=1)

                # for child in squash_children:
                #     mc.parent(child, face_squash_null)

                # # add mult offset for head squash

                # squash_mult_mdl = mc.createNode(
                #     'multDoubleLinear', n='squash_mult')
                # mc.connectAttr(squash_sqrt + '.ox', squash_mult_mdl + '.i1')
                # mc.connectAttr(
                #     head_squash_anim + '.sy', squash_mult_mdl + '.i2')

                # mc.connectAttr(
                #     squash_mult_mdl + '.o', face_squash_null + '.sy', f=1)

                # # body squash fix

                # body_squash_scale = mc.group(em=1, w=1, n='body_squash_scale')
                # null_parent = mc.listRelatives(
                #     face_squash_null, p=1, typ='transform')[0]
                # mc.parent(body_squash_scale, null_parent)
                # mc.parent(face_squash_null, body_squash_scale)
                # body_squash_scale_adl = mc.createNode(
                #     'addDoubleLinear', n=body_squash_scale + '_adl')
                # mc.connectAttr(
                #     body_squash_dfm + '.factor', body_squash_scale_adl + '.i1')
                # mc.setAttr(body_squash_scale_adl + '.i2', 1)
                # mc.connectAttr(
                #     body_squash_scale_adl + '.o', body_squash_scale + '.sy')
                # Raph code end

                patches.squash_scale_patch()

            scale_null = patches.insert_child_null(
                'face_anim_root', 'face_anim_scale_null')
            mc.scaleConstraint('head', scale_null)

        patches.resize_character()
        if asset not in facial_exceptions:
            # Add locator shape to baking_proxy item
            logger.info('Looking for baking_proxy...')
            baking_proxies = mc.ls('cgfxShader_baking_proxy', type='transform')
            if not baking_proxies:
                raise RuntimeError('No baking_proxy item could be found')
            elif len(baking_proxies) > 1:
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
