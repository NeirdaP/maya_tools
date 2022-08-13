from smks_core.logging import LOGGER
from smks_core.utils.maya import pymel_tools
from supa.lib.py_tools.features.pymonk.model.limb_loc import LimbLoc
import maya.cmds as cmds


class LimbBuilder(LimbLoc):

    def parent(self, child_item, parent_item):
        self.get_limb_type()
        # pm.parent(child_item, parent_item)


def get_children(item):
    """
    :return: list of item's children transforms
    :rtype: list
    """
    py_item = pymel_tools.get_pymel_item(item)
    return py_item.listRelatives(type='transform')


def create_guides(limb_loc):
    """
    Create one or more guides from limb_loc stored data
    :param limb_loc:
    :type limb_loc: model.character.limbs.LimbLoc
    """
    name = limb_loc.name()
    LOGGER.info('name: {}'.format(name))

    #limb_type = limb_loc.get_value('limb_type')
    limb_type = cmds.getAttr(name + '.limb_type')
    LOGGER.info('limb_type: {}'.format(limb_type))

    #segments = limb_loc.get_value('segments')
    segments = cmds.getAttr(name + '.segments')
    LOGGER.info('segments: {}'.format(segments))

    raise NotImplementedError('Not implemented yet.')


def build_limb(limb_loc):
    """
    Create joints and controllers from limb_loc stored data
    :param limb_loc:
    :type limb_loc: model.character.limbs.LimbLoc
    """
    name = limb_loc.name()
    LOGGER.info('name: {}'.format(name))

    limb_type = limb_loc.get_value('limb_type')
    LOGGER.info('limb_type: {}'.format(limb_type))

    segments = limb_loc.get_value('segments')
    LOGGER.info('segments: {}'.format(segments))

    build_fk = limb_loc.get_value('build_fk')
    LOGGER.info('build_fk: {}'.format(build_fk))

    build_ik = limb_loc.get_value('build_ik')
    LOGGER.info('build_ik: {}'.format(build_ik))

    create_joints(positions_list)

    create_controllers(positions_list, colors_list)

    raise NotImplementedError('Not implemented yet.')


def unbuild_limb(limb_loc):
    """
    Delete joints and controllers associated to limb_loc
    :param limb_loc:
    :type limb_loc: model.character.limbs.LimbLoc
    """
    joints = limb_loc.get_value('joints')
    LOGGER.info('joints: {}'.format(joints))

    controllers = limb_loc.get_value('controllers')
    LOGGER.info('controllers: {}'.format(controllers))

    system_nodes = limb_loc.get_value('system_nodes')
    LOGGER.info('system_nodes: {}'.format(system_nodes))

    raise NotImplementedError('Not implemented yet.')
