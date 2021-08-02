"""Hook Module."""
import sys
import traceback
import logging
import maya.cmds as mc
from smks_studio.flow.organ.project.bank import asset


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

    # logger.info('flow_shad_anim:', flow_shad_anim)
    # logger.info('flow_shad_anim.name():', flow_shad_anim.name())
    # logger.info('flow_shad_anim.asset:', flow_shad_anim.asset)
    # logger.info('flow_shad_anim.asset.name():', flow_shad_anim.asset.name())
    # logger.info('type(flow_shad_anim.asset):', type(flow_shad_anim.asset))
    # logger.info('type(asset.Prop)', type(asset.Prop))
    # logger.info('type is Prop: {}'.format(type(flow_shad_anim.asset) is asset.Prop))
    # logger.info('flow_shad_anim.get_work_file():', flow_shad_anim.get_work_file())

    asset_name = flow_shad_anim.asset.name()
    asset_type = type(flow_shad_anim.asset)
    logger.info('Current Asset is named {} (type: {})'.format(
        asset_name, asset_type))
    if asset_type is asset.Prop:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))
    if asset_type is asset.Char:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))

        scale_value = SCALE_TABLE.get(asset_name, None)
        if scale_value is None:
            logger.info('{}Could not find {} in scale_table...'.format(
                SPACE * 2, asset_name))
        logger.info('{}Applying Scale...'.format(SPACE * 2))
        attributes = [
            'placer_Ctrl.Character_Scale',
            'superROOT.globalScale',
        ]
        for attribute in attributes:
            if mc.objExists(attribute):
                mc.setAttr(attribute, scale_value)
                logger.info('{}Applied scale {} to {}'.format(
                    SPACE * 2, scale_value, attribute))
            else:
                logger.info('{}Attribute {} does not exist.'.format(
                    SPACE * 2, attribute))
    if asset_type is asset.Set:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))
    if asset_type is asset.Cam:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))

except Exception:
    traceback.print_exc()
finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################

logger.removeHandler(handler)
