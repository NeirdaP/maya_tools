"""Hook Module."""
import sys
import traceback
import logging
import maya.cmds as mc


# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)
SPACE = ' ' * 4

SCALE_TABLE = {
    'Giant': 11.5,
    'SkeletonKing': 12,
    'Goblin': 7.0,
    'SpearGoblin': 7.0,
    'Barbarian': 10.0,
    'King': 9.5,
    'ArcherQueen': 10.0,
    'HogRider': 10.0,
    'Skeleton': 7,
    'BabyDragon': 6.5,
    'Hog': 10.0,
    'Musketeer': 10.0,
    # 'KingTower': 10.0,
    # 'PrincessTower': 10.0,
    # 'Barrier': 5.0,
    # 'Cannon': 1.0,
    # 'Spear': 10.0,
    # 'Target': 1.0,
    # 'Tree': 10.0,
    # 'Camp': 10.0,
}

print BALISE

# LOGGER SETTING ##############################################################
logger = logging.getLogger()
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)

try:
    # START ###################################################################
    logger.info('Start...')

    logger.info('Imports...')
    from smks_studio.flow.organ.project.bank import asset as kbr_asset
    from smks_core.utils.maya import animation
    from smks_core.pipe import kabaret_tools

    logger.info('Getting asset...')
    asset = kabaret_tools.get_asset(flow_shad_anim)
    asset_name = kabaret_tools.get_asset_name(asset)
    asset_type = kabaret_tools.get_asset_type(asset)
    logger.info('Current Asset is named {} (type: {})'.format(
        asset_name, asset_type))
    if asset_type is kbr_asset.Prop:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))
    if asset_type is kbr_asset.Char:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))

        scale_value = SCALE_TABLE.get(asset_name, None)
        if scale_value is None:
            logger.info('{}Could not find {} in scale_table...'.format(
                SPACE * 2, asset_name))
        logger.info('{}Applying Scale...'.format(SPACE * 2))
        attributes = [
            'placer_Ctrl.Character_Scale',
            'superROOT.globalScale',
            'c_position_anim.lineupSize',
        ]
        for attribute in attributes:
            if mc.objExists(attribute):
                mc.setAttr(attribute, scale_value)
                logger.info('{}Applied scale {} to {}'.format(
                    SPACE * 2, scale_value, attribute))
            else:
                logger.info('{}Attribute {} does not exist.'.format(
                    SPACE * 2, attribute))
    if asset_type is kbr_asset.Set:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))
    if asset_type is kbr_asset.Cam:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))

    animation.remove_all_anim_curves()

except Exception:
    traceback.print_exc()
finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################

logger.removeHandler(handler)
