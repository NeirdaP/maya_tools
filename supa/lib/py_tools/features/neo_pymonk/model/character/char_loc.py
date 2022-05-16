from smks_core.rigging.model_loc._main import ModelLoc
from smks_core.utils.maya import pymel_tools


class CharLoc(ModelLoc):
    _transformClassID = 'char_loc'


@pymel_tools.registrer_virtual_class(CharLoc)
def list_char_locs():
    """
    List all existing instances of CharLoc in the scene.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: All instances of CharLoc in the scene.
    :rtype: list
    """
    return pymel_tools.list_virtual_instances(CharLoc)


@pymel_tools.registrer_virtual_class(CharLoc)
def create_new_char_loc(name):
    """
    Create a new CharLoc Pymel instance using
    create_new_unique_virtual_instance() function.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: new CharLoc instance
    :rtype: CharLoc
    """
    return pymel_tools.create_new_unique_virtual_instance(name, CharLoc)
