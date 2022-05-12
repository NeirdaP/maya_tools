# import pprint
from . import lib
from maya_tools.supa.lib.py_tools.features.pymonk.model.limbs import abstract_limb


def register_limb_type(limb_type):
    """Register given limb_type into _LIMB_TYPES gobal variable."""
    lib.register_limb_type(limb_type._get_type(), limb_type)


def is_valid_type(limb_type):
    """Return True if provided limb_type is valid and False otherwise."""
    return limb_type in lib.get('LIMB_TYPES')


def get_limb_types():
    return lib.get('LIMB_TYPES').keys()

class Jaw(abstract_limb.Limb):
    def __init__(self, parent):
        super(Jaw, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

class Mouth(abstract_limb.Limb):
    def __init__(self, parent):
        super(Mouth, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

class Nose(abstract_limb.Limb):
    def __init__(self, parent):
        super(Nose, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 3
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

class Nostril(abstract_limb.Limb):
    def __init__(self, parent):
        super(Nostril, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 1
        self._default_offset = [0, 0, 2]
        self._default_orient = [1, 0, 0]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

class Brow(abstract_limb.Limb):
    def __init__(self, parent):
        super(Brow, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

class Cheek(abstract_limb.Limb):
    def __init__(self, parent):
        super(Cheek, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [1, 0, 0]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

class Corner(abstract_limb.Limb):
    def __init__(self, parent):
        super(Corner, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

class LidHigh(abstract_limb.Limb):
    def __init__(self, parent):
        super(LidHigh, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

class LidLow(abstract_limb.Limb):
    def __init__(self, parent):
        super(LidLow, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

register_limb_type(Mouth)
register_limb_type(Nose)
register_limb_type(Nostril)
register_limb_type(Brow)
register_limb_type(Cheek)
register_limb_type(Corner)
register_limb_type(LidHigh)
register_limb_type(LidLow)