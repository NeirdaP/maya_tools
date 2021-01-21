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

            face_squash_null = 'face_squash_null'

            if mc.objExists(face_squash_null):

                patches.squash_scale_patch()

            scale_null = patches.insert_child_null(
                'face_anim_root', 'face_anim_scale_null')
            mc.scaleConstraint('head', scale_null)

        # rotate orders
        jnt_rotate_order_exeption = ('Pam')
        ro_dict = {'xyz' : 0, 'yzx': 1, 'zxy' : 2, 'xzy' : 3, 'yxz' : 4, 'zyx' : 5}

        side_xzy_ctrl_list = ['%s_wrist_fk','%s_elbow_fk', '%s_arm', '%s_leg']
        side_xzy_jnt_list = ['wrist_%s_fk', 'lowerArm_%s_fk']

        xzy_ctrl_list = ['head', 'neck', 'chest', 'torso', 'hips']
        xzy_jnt_list = ['neck_guide']

        side_yzx_ctrl_list = ['%s_shoulder_fk', '%s_clavicle']
        side_yzx_jnt_list = ['upperArm_%s_fk']

        for side in ['L', 'R']:

            for ctrl_list, ro in zip((side_xzy_ctrl_list, side_yzx_ctrl_list), ('xzy', 'yzx')):
                for ctrl in ctrl_list:
                    mc.setAttr('%s.ro'%(ctrl%side), e=1, k=1)
                    mc.setAttr('%s.ro'%(ctrl%side), ro_dict[ro])
           
            if asset not in jnt_rotate_order_exeption:

                for jnt_list, ro in zip((side_xzy_jnt_list, side_yzx_jnt_list), ('xzy', 'yzx')):
                    for jnt in jnt_list:
                        mc.setAttr('%s.ro'%(jnt%side), e=1, k=1)
                        mc.setAttr('%s.ro'%(jnt%side), ro_dict[ro])

        for ctrl in xzy_ctrl_list:
            mc.setAttr('%s.ro'%(ctrl), e=1, k=1)
            mc.setAttr('%s.ro'%(ctrl), ro_dict['xzy'])

        if asset not in jnt_rotate_order_exeption:

            for jnt in xzy_jnt_list:
                mc.setAttr('%s.ro'%(jnt), e=1, k=1)
                mc.setAttr('%s.ro'%(jnt), ro_dict['xzy'])

            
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
