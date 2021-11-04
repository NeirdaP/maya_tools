# import os
import sys
from smks_core.utils.python import logging_tools
import traceback
import maya.cmds as mc
import pymel.core as pm
from smks_studio.flow.organ.project.bank import asset as kbr_asset
from smks_core.pipe import tools
from smks_core.rigging import attributes
from smks_core.pipe import kabaret_tools

# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)
SPACE = ' ' * 4

SCALE_TABLE = {
    'CarrotsBale': 0.594,
    'RadishBale': 0.385,
    'Pineapple': 0.651,
    'Grape_S4': 0.589,
    'Pear': 2.809,
    'EatenPear': 2.809,
    'Apple_S4': 0.794,
    'HoloDome': 1.312,
    'HoloSun': 0.748,
    'Endive': 0.479,
    'Tablet': 1.332,
    'AppleBasket': 0.741,
    'WatermelonSlice': 0.644,
    'EatenWatermelon': 0.644,
    'MagnifyingGlass': 1.166,
    'CarrotsPot': 1.086,
    'CeleryPot': 1.086,
    'CucumbersPot': 1.086,
    'PeppersPot': 1.086,
    'ButternutSquash': 1.363,
    'FruitsCrate': 1.242,
    'EatenMelon': 0.77,
    'Melon': 0.77,
    'MelonCut': 0.718,
    'Mango': 4.62,
    'Controller': 1.4,
    'Strawberry': 1.15,
    'Plum': 0.93,
    'EatenPlum': 0.93,
    'Liana': 1.76,
    'Watermelon': 0.42,
    'PopcornPot': 1.428,
    'BowlRadishChilliPepperOnion': 1.45,
    'Pepper': 1.27,
    'ChilliPepper': 1.25,
}
POSITION_ANIM = 'c_position_anim'
MSH_GRP = 'msh_grp'

print BALISE

# LOGGER SETTING ##############################################################
logger = LOGGER.getLogger()
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

try:
    from smks_core.utils.maya import animation, references
    from smks_core.rigging import rig_tools, selection_sets
    from supa.lib.py_tools.projects.veggi import teeth_visibility_patch

    logger.info('file: {}'.format(__file__))
    asset = kabaret_tools.get_asset(flow_shad_anim)
    asset_name = kabaret_tools.get_asset_name(asset)
    asset_type = kabaret_tools.get_asset_type(asset)
    logger.info('Current Asset is named {} (type: {})'.format(
        asset_name, asset_type))
    if asset_type is kbr_asset.Prop:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))
    if asset_type is kbr_asset.Char:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))

    # Update Vray User Attribute ----------------------------------------------
    msh_grps = pm.ls(MSH_GRP, type='transform')
    bksn_content = []
    for msh_grp in msh_grps:
        kabaret_tools.update_item_vray_attr_from_asset(msh_grp, asset)
    # -------------------------------------------------------------------------

    # Create BKSN -------------------------------------------------------------
    if msh_grps:
        bksn_content = msh_grps
        amount = len(msh_grps)
        if amount == 1:
            logger.info(
                "A mesh_group '{}' has been found. Adding it to bksn..."
                .format(msh_grps[0]))
        else:
            logger.info(
                "{} mesh_groups have been found. Adding them to bksn..."
                .format(amount))
    else:
        bksn_content = mc.spaceLocator(n='default_bksn_content')

    tools.add_to_BKSN(asset, bksn_content)
    # -------------------------------------------------------------------------

    # Selection sets ----------------------------------------------------------
    full_body_anim_set_name = 'full_body_anim_set'
    anim_set_name = 'anim_set'
    all_anim_set_name = 'all_anim_set'

    if mc.objExists(full_body_anim_set_name):
        mc.rename(full_body_anim_set_name, all_anim_set_name)

    anim_set = ''
    if not mc.objExists(anim_set_name):
        # Update anim_set with facial controllers
        anim_set = selection_sets.create_pattern_set(
            '*_anim', set_name=anim_set_name,
            remove_name_pattern=None, fill_existing=True, delete_old=False)
    else:
        anim_set = str(anim_set_name)
    logger.info('Created anim_set: {}'.format(anim_set))

    all_anim_set = selection_sets.create_pattern_set(
        anim_set, set_name=all_anim_set_name,
        remove_name_pattern=None, fill_existing=True, delete_old=False)

    if mc.objExists("facial:*"):
        # Update anim_set with facial controllers
        facial_anim_set = selection_sets.create_pattern_set(
            'facial:*_anim', set_name='facial:anim_set',
            remove_name_pattern=None, fill_existing=True, delete_old=False)
        mc.sets(facial_anim_set, addElement=all_anim_set)
    # -------------------------------------------------------------------------

    # Animation Curves
    animation.remove_anim_curves(anim_set_name=all_anim_set_name)
    # -------------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    references.import_references()

    logger.info('Applying teeth_visiblity_patch...')
    teeth_visibility_patch.run()

    # Scale
    scale_value = SCALE_TABLE.get(asset_name, None)
    if scale_value is None:
        logger.info('{}Could not find {} in scale_table...'.format(
            SPACE * 2, asset_name))
    logger.info('{}Applying Scale...'.format(SPACE * 2))
    lineup_attributes = [
        '{}.lineupSize'.format(POSITION_ANIM),
    ]
    for attribute in lineup_attributes:
        if not mc.objExists(attribute):
            logger.info('{}Attribute {} does not exist.'.format(
                SPACE * 2, attribute))
            attributes.add_scale_attributes(pm.PyNode(POSITION_ANIM))

        logger.info('{}Applying scale {} to {}...'.format(
            SPACE * 2, scale_value, attribute))
        mc.setAttr(attribute, scale_value, lock=True)
        logger.info('{}Applied scale {} to {}'.format(
            SPACE * 3, scale_value, attribute))

    rig_tools.lock_rig()

except Exception:
    traceback.print_exc()
finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################

logger.removeHandler(handler)
