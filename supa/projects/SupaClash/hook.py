"""Hook Module."""
import sys
import logging
import traceback
import maya.cmds


# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)
SPACE = ' ' * 4

print BALISE

# LOGGER SETTING ##############################################################
logger = logging.getLogger()
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# LOG SYS.PATH ################################################################
logger.debug('sys.path:')
for path in sys.path:
    logger.debug('{}- {}'.format(SPACE, path))

try:
    # START ###################################################################
    logger.info('Start...')
    # from . import lib
    # from supa.tools.lib.py_tools.maya import scene
    from supa.tools.lib.py_tools.maya import references
    from supa.tools.lib.py_tools.maya import animation
    # from supa.tools.lib.py_tools.maya import create_items
    from supa.tools.lib.py_tools.pipe import tools
    # from supa.tools.lib.py_tools.rigging import selection_sets
    from supa.tools.lib.py_tools.rigging import rig_tools
    from supa.projects.SupaClash import selection_sets

    # # Set Env Variables from Project.Lib ------------------------------------
    # ANIM_SET_NAME = str(lib.ANIM_SET_NAME)
    # ALL_ANIM_SET_NAME = str(lib.ALL_ANIM_SET_NAME)
    # MSH_GRP = str(lib.MSH_GRP)

    # # Update Vray User Attribute --------------------------------------------
    # if 'prime' not in tools.get_scene_info('asset'):
    #     tools.update_vray_attr_from_asset(msh_grp=MSH_GRP)
    # # -----------------------------------------------------------------------

    # anim_set = ''
    # ctrl_set = 'ctrl_set'
    # anim_set = 'anim_set'
    # all_anim_set = 'all_anil_set'
    # if not maya.cmds.objExists(ANIM_SET_NAME):
    #     # Update anim_set with facial controllers
    #     anim_set = selection_sets.create_pattern_set(
    #         '*_Ctrl', set_name=ANIM_SET_NAME,
    #         remove_name_pattern=None, fill_existing=True, delete_old=False)
    # else:
    #     anim_set = str(ANIM_SET_NAME)
    # logging.info('Created anim_set: {}'.format(anim_set))

    # all_anim_set = selection_sets.create_pattern_set(
    #     anim_set, set_name=ALL_ANIM_SET_NAME,
    #     remove_name_pattern=None, fill_existing=True, delete_old=False)
    # logging.info('Created all_anim_set: {}'.format(all_anim_set))

    # if maya.cmds.objExists("facial:*"):
    #     # Update anim_set with facial controllers
    #     facial_anim_set = selection_sets.create_pattern_set(
    #         'facial:*_anim', set_name='facial:anim_set',
    #         remove_name_pattern=None, fill_existing=True, delete_old=False)
    #     try:
    #         maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
    #     except Exception as e:
    #         print e
    # -----------------------------------------------------------------------
    # all_anim_set = selection_sets.create_suffix_sets(
    #     ('Ctrl', 'anim'), global_set=True, indent=1)[0]

    my_inst = selection_sets.SelectionSets()
    all_anim_set = my_inst.create_character_sets()

    # Animation Curves
    logging.info('all_anim_set: {}'.format(all_anim_set))
    animation.remove_anim_curves(anim_set_name=all_anim_set)
    # -----------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    logger.info('Importing references...')
    references.import_references()

    SCALE_TABLE = {
        'Barbarian': 10.0,
        'King': 10.0,
        'Goblin': 7.0,
        'SpearGoblin': 7.0,
        # 'KingTower': 10.0,
        # 'PrincessTower': 10.0,
        'Barrier': 5.0,
        'Cannon': 1.0,
        'Spear': 10.0,
        'Target': 1.0,
        # 'Tree': 10.0,
        'Camp': 10.0,
    }
    asset = tools.get_scene_info('asset')
    logger.info('asset: {}'.format(asset))

    asset_type = tools.get_scene_info('asset_type')
    logger.info('asset_type: {}'.format(asset_type))

    logger.info('Getting scale_value from SCALE_TABLE...')
    scale_value = SCALE_TABLE.get(asset, 1.0)
    logger.info('scale_value: {}'.format(scale_value))

    maya.cmds.lockNode('*', lock=False)
    if asset_type == 'CHARS':
        maya.cmds.setAttr('placer_Ctrl.Character_Scale', scale_value)
        # root_item = 'cRoot'
        # logger.info('Unlocking root_item: {}'.format(root_item))
        # if maya.cmds.objExists(root_item):
        #     scene.lock_node(root_item, False)
        # rig_tools.clean_rig()
    elif asset_type == 'PROPS':
        maya.cmds.setAttr(
            'c_position_anim.scale', scale_value, scale_value, scale_value)
    else:
        logging.warning('Unrecognized asset_type {}'.format(asset_type))

    sides = ('Lf', 'Rt')
    items = (
        'armFk',
        'legFk',
    )
    for side in sides:
        for item in items:
            for increment in (1, 2):
                item_name = '{}_{}_{}_Ctrl'.format(side, item, increment)
                for channel in ('scale', 'sx', 'sy', 'sz'):
                    maya.cmds.setAttr(
                        '{}.{}'.format(item_name, channel),
                        keyable=True, lock=False)

    rig_tools.lock_rig()

except Exception:
    traceback.print_exc()

finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################
