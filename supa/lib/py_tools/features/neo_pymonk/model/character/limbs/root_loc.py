from smks_core.rigging.model_loc._main import ModelLoc
from .limb import limb_loc
from smks_core.utils.maya import pymel_tools


class RootLoc(ModelLoc):
    _transformClassID = 'root_loc'


@pymel_tools.registrer_virtual_class(RootLoc)
def get_root_loc():
    transform = pymel_tools.get_virtual_instance_from_name('root', RootLoc)
    if not transform.getShapes():
        limb_loc.add_axes_locator_shape(transform)
    return transform


@pymel_tools.registrer_virtual_class(RootLoc)
def list_root_locs():
    """
    List all existing instances of CharLoc in the scene.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: All instances of CharLoc in the scene.
    :rtype: list
    """
    return pymel_tools.list_virtual_instances(RootLoc)
