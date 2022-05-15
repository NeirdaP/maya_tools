from smks_core.rigging.model_loc._main import ModelLoc
from smks_core.rigging import model_loc


class CharLoc(ModelLoc):
    _transformClassID = 'char_loc'


def list_char_locs(indent=0):
    model_loc.list_virtual_instances(CharLoc, 'char_loc')


def create_new_char_loc(char_loc_name):
    """
    Create a new CharLoc Pymel instance using Pymel's virtualClasses
    registration methods.
    """
    model_loc.create_new_model_loc(char_loc_name, class_type=CharLoc)
