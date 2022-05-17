from smks_core.rigging.model_loc._main import ModelLoc
from smks_core.utils.maya import pymel_tools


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
    return pymel_tools.create_new_unique_virtual_instance(name, LimbLoc)
