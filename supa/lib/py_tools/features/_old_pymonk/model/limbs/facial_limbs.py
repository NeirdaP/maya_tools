# import pprint
from . import lib
from maya_tools.supa.lib.py_tools.features.pymonk.model.limbs import abstract_limbs

class Jaw(abstract_limbs.Limb):
    def __init__(self, parent):
        super(Jaw, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()


class Mouth(abstract_limbs.Limb):
    def __init__(self, parent):
        super(Mouth, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()


class Nose(abstract_limbs.Limb):
    def __init__(self, parent):
        super(Nose, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 3
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()


class Nostril(abstract_limbs.Limb):
    def __init__(self, parent):
        super(Nostril, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 1
        self._default_offset = [0, 0, 2]
        self._default_orient = [1, 0, 0]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()


class Brow(abstract_limbs.Limb):
    def __init__(self, parent):
        super(Brow, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()


class Cheek(abstract_limbs.Limb):
    def __init__(self, parent):
        super(Cheek, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [1, 0, 0]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()


class Corner(abstract_limbs.Limb):
    def __init__(self, parent):
        super(Corner, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()


class LidHigh(abstract_limbs.Limb):
    def __init__(self, parent):
        super(LidHigh, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()


class LidLow(abstract_limbs.Limb):
    def __init__(self, parent):
        super(LidLow, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()

