from smks_core.rigging.model_loc._main import ModelLoc
from smks_core.utils.maya import pymel_tools
import maya.cmds as cmds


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
    cmds.addAttr( name, longName='limb_loc_boolean', attributeType='bool' )
    return new_limb_loc

def add_and_link_limb_loc_attribute(maya_node_name, limb_loc_name):
    cmds.addAttr( maya_node_name, longName='limb_loc_boolean', attributeType='bool' )
    cmds.connectAttr(limb_loc_name + '.limb_loc_boolean', maya_node_name + '.limb_loc_boolean')