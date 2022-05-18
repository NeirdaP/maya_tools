from smks_core.rigging.model_loc._main import ModelLoc
from smks_core.utils.maya import pymel_tools
import maya.cmds as cmds
from smks_core.logging import LOGGER
import pymel.core as pm


class LimbLoc(ModelLoc):
    _transformClassID = 'limb_loc'


@pymel_tools.registrer_virtual_class(LimbLoc)
def list_limb_locs():
    """
    List all existing instances of LimbLoc in the scene.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: All instances of LimbLoc in the scene.
    :rtype: list
    """
    return pymel_tools.list_virtual_instances(LimbLoc)


@pymel_tools.registrer_virtual_class(LimbLoc)
def create_new_limb_loc(name):
    """
    Create a new LimbLoc Pymel instance using
    create_new_unique_virtual_instance() function.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: new LimbLoc instance
    :rtype: LimbLoc
    """
    new_limb_loc = pymel_tools.create_new_unique_virtual_instance(name, LimbLoc)
    new_limb_loc.set_value('position', [0,0,0])
    new_limb_loc.set_value('direction', [0,0,0])
    new_limb_loc.set_value('type', '')
    new_limb_loc.set_value('color', '')

    cmds.addAttr(name, longName='guides', attributeType='bool')
    cmds.addAttr(name, longName='controllers', attributeType='bool')
    cmds.addAttr(name, longName='skin_joints', attributeType='bool')
    cmds.addAttr(name, longName='system_nodes', attributeType='bool')

    return new_limb_loc


def add_and_link_limb_loc_attribute(maya_node_name, limb_loc_name, type):
    if is_valid_type(type):
        cmds.addAttr( maya_node_name, longName='limb_loc_boolean', attributeType='bool' )
        cmds.connectAttr(limb_loc_name + '.' + type, maya_node_name + '.limb_loc_boolean')


def get_limb_loc_connections(limb_loc_name, type):
    if is_valid_type(type):
        return cmds.listConnections( limb_loc_name + '.' + type, d=True, s=False )


def get_all_connections(limb_loc_name):
    list_type = ['guides', 'controllers', 'skin_joints', 'system_nodes']
    connections_dict = {}
    for type in list_type:
        connections_dict[type] = get_limb_loc_connections(limb_loc_name, type)
    return connections_dict


def is_valid_type(type):
    list_type = ['guides', 'controllers', 'skin_joints', 'system_nodes']
    if type not in list_type:
        LOGGER.info('type : {}, is not a valid type'.format(type))
        return False
    else:
        return True


def limb_loc_hierarchy_to_dict(limb_loc_name):
    hierarchy_dict = {}
    hierarchy_dict['safe_model'] = str(cmds.getAttr(limb_loc_name + '._safe_model'))
    if pm.listRelatives(limb_loc_name, type=pm.nt.Transform) == []:
        hierarchy_dict['children'] = []
    else:
        children_dict = {}
        for child_loc in pm.listRelatives(limb_loc_name, type=pm.nt.Transform):
            children_dict[str(child_loc)] = limb_loc_hierarchy_to_dict(str(child_loc))
        hierarchy_dict['children'] = children_dict
    return hierarchy_dict