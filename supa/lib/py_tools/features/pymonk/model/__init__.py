from smks_core.logging import LOGGER
from smks_core.utils.maya import pymel_tools
import pymel.core as pm
from .limb_loc import LimbLoc
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCModel


class PymonkModel(AbstractMVCModel):

    def __init__(self):
        super(PymonkModel, self).__init__()


def get_limb_loc(name):
    LOGGER.info('Getting LimbLoc instance fron name {} ...'.format(name))
    limb_loc_instance = pymel_tools.get_virtual_instance_from_name(name,
                                                                   LimbLoc)
    LOGGER.info('limb_loc: {}'.format(limb_loc_instance))
    return limb_loc_instance


def list_limb_locs():
    """
    List all existing instances of CharLoc in the scene.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: All instances of CharLoc in the scene.
    :rtype: list
    """
    return pymel_tools.list_virtual_instances(LimbLoc)


def get_limb_locs_of_type(limb_type):
    """
    Return a list of limb_loc instances of the given limb_type
    :param type: limb_type
    :type type: str, unicode
    :return: list of limb_loc instances
    :rtype: list
    """
    limb_locs_of_type = []
    for limb_loc in list_limb_locs():
        if limb_loc.limb_type.get() == limb_type:
            limb_locs_of_type.append(limb_loc)
    return limb_locs_of_type


def list_root_locs():
    root_locs = []
    for limb_loc in list_limb_locs():
        if limb_loc.limb_type.get() == 'root':
            root_locs.append(limb_loc)
    return root_locs


def limb_loc_hierarchy_to_dict(limb_loc_name):
    """
    turn the maya hierarchy from the limb_loc into a dict that will include the
    values in the safe model (obsolete ?) and it's children
    :param limb_loc_name: string
    :return: dict
    """
    hierarchy_dict = {}
    hierarchy_dict['safe_model'] = str(cmds.getAttr(
        limb_loc_name + '._safe_model'))
    if pm.listRelatives(limb_loc_name, type=pm.nt.Transform) == []:
        hierarchy_dict['children'] = []
    else:
        children_dict = {}
        for child_loc in pm.listRelatives(limb_loc_name, type=pm.nt.Transform):
            # recursive function to get all the informations from the children
            children_dict[str(child_loc)] = limb_loc_hierarchy_to_dict(
                str(child_loc))
        hierarchy_dict['children'] = children_dict
    return hierarchy_dict
