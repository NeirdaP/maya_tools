"""Hook Module."""
import sys
import traceback
import logging
import maya.cmds as mc
from supa.lib.py_tools.projects.Royale import royale_tools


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
    'Barbarian_LGT': 10.0,
    'King': 9.5,
    'ArcherQueen': 10.7,
    'HogRider': 10.0,
    'Skeleton': 7,
    'BabyDragon': 6.5,
    'Hog': 10.0,
    'Musketeer': 10.0,
    'GoldenKnight': 12.5,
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

    animation.remove_all_anim_curves()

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

        scale_attrs = {
            'placer_Ctrl': 'Character_Scale',
            'superROOT': 'globalScale',
            'c_position_anim': 'lineupSize',
        }
        for controller in scale_attrs.keys():
            if mc.objExists(controller):

                # Set Global Scale
                attribute = '{}.{}'.format(
                    controller, scale_attrs.get(controller))
                if not mc.objExists(attribute):
                    raise AttributeError(
                        'Controller \'{}\' has no \'{}\' attribute'.format(
                            controller, attribute))
                mc.setAttr(attribute, scale_value)
                logger.info('{}Applied scale {} to {}'.format(
                    SPACE * 2, scale_value, attribute))

                # Add Color Switch
                logging.info(
                    '{}Adding color_switch to controller \'{}\'...'.format(
                        SPACE, controller))
                color_attribute = '{}.color'.format(controller)
                if not mc.objExists(color_attribute):
                    logging.info(
                        'Controller \'{}\' has no \'color\' attribute'.format(
                            controller))
                    royale_tools.add_color_attr(controller)
                royale_tools.set_script_job(color_attribute)
            else:
                logger.info('{}Controller \'{}\' does not exist.'.format(
                    SPACE * 2, controller))
    if asset_type is kbr_asset.Set:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))
    if asset_type is kbr_asset.Cam:
        logger.info('{}Type {} detected'.format(SPACE, asset_type))

except Exception:
    traceback.print_exc()
finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################

logger.removeHandler(handler)
