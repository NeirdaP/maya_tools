from smks_core.src.smks_utils.logging import LOGGER
import maya.cmds as cmds

LOGGER = LOGGER.getLogger(':')
LOGGER.setLevel(LOGGER.INFO)


def create_anim_set(anim_set_name='anim_set'):
    LOGGER.debug('Looking for every "*_anim" item in the scene...')
    anims = cmds.ls('*_anim', sn=True)

    if not len(anims):
        LOGGER.debug(
            'No "*_anim" item could be found in the scene. '
            'Set creation aborted.')
        return ''

    for anim in anims:
        LOGGER.debug('    - {}'.format(anim))

    anim_set = cmds.sets(anims, name=anim_set_name)
    LOGGER.debug('Created: {}'.format(anim_set))

    return anim_set


def update_anim_set(anim_set_name='anim_set'):
    '''
    anim_set_name = 'controls_set'
    anim_set_name = 'control_set'
    '''

    # check if anim_set exists
    controllers_set = ''

    if not cmds.objExists(anim_set_name):
        LOGGER.debug("    {} doesn't exist yet.".format(anim_set_name))
    else:
        LOGGER.debug("{} already exists. Deleting it...".format(anim_set_name))
        cmds.delete(anim_set_name)

        LOGGER.debug("Creating {}...".format(anim_set_name))
        controllers_set = create_anim_set(anim_set_name=anim_set_name)

    if not controllers_set:
        LOGGER.error('Could not find any appropriate controllers_set.')
        return ''

    LOGGER.debug(
        "Returning controllers_set's name: {}".format(controllers_set))
    return controllers_set
