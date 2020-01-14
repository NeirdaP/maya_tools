import pprint
import logging
from . import limb


_LIMB_TYPES = {}


def register_limb_type(limb_type):
    """Register given limb_type into _LIMB_TYPES gobal variable."""
    global _LIMB_TYPES
    _LIMB_TYPES[limb_type.get_type()] = limb_type


def is_valid_type(limb_type):
    """Return True if provided limb_type is valid and False otherwise."""
    global _LIMB_TYPES
    return limb_type in _LIMB_TYPES


def get_limb_types():
    return _LIMB_TYPES.keys()


# Abstract limbs
class SidedLimb(limb.Limb):
    def __init__(self, parent):
        super(SidedLimb, self).__init__(parent)
        self._default_side = 'l'
        self._default_color = 'blue'


class Root(limb.Limb):
    def __init__(self, char):
        self._limb_count = 0
        super(Root, self).__init__(None)
        self.char = char
        self._default_offset = [0, 50, 0]
        self._default_color = 'green'

    def depth(self):
        return 0

    def path(self):
        return self.name()

    def finalize(self, descendant):
        logger = self._init_logger('finalize')
        logger.debug('finalize: {}'.format(descendant.get_type()))
        descendant._global_index = self._limb_count
        self._limb_count += 1

    def update_nice_names(self):
        logger = self._init_logger('update_nice_names')
        logger.debug('update_nice_names() {}...'.format(self))

        # Update limbs_by_type dictionnary
        logger.debug('updating limbs_by_type...')
        limbs_by_type = {}
        self._add_children_limbs(limbs_by_type=limbs_by_type)

        logger.debug('')
        logger.debug('limbs_by_type:')
        if logger.level == logging.DEBUG:
            pprint.pprint(limbs_by_type)        # print limbs_by_type

        # Update nice_names
        for typ, limbs in limbs_by_type.iteritems():
            if len(limbs) <= 1:
                continue
            index_to_limb = {}
            for limb_to_update in limbs:
                index_to_limb[limb_to_update._global_index] = limb_to_update
            indices = index_to_limb.keys()
            indices.sort()
            increment = 1
            for index in indices:
                sorted_limb = index_to_limb[index]
                nice_name = (
                    '{}{}'.format(sorted_limb.get_limb_name(), increment))
                logger.debug('nice_name: {}'.format(nice_name))

                logger.debug("Updating limb's nice_name...".format(nice_name))
                sorted_limb._set_nice_name(nice_name)
                logger.debug(
                    "{}._set_nice_name({})...".format(sorted_limb, nice_name))

                increment += 1

        return limbs_by_type

    def _create_items(self, item_type):
        # ask Root to update nice_names
        # (in case of multiple limbs of the same kind like arm1, arm2)
        self.update_nice_names()
        super(Root, self)._create_items(item_type)


class Spine(limb.Limb):
    def __init__(self, parent):
        super(Spine, self).__init__(parent)
        self._default_segments = 3
        logger = self._init_logger('__init__')
        logger.setLevel(logging.DEBUG)
        segments = self.get_segments()
        logger.debug('segments: {}'.format(segments))
        self._default_length = 15
        self._default_offset = [0, 2, 0]
        self._default_orient = [0, 1, 0]

        self._init_limb()


class Shoulders(limb.Limb):
    def __init__(self, parent):
        super(Shoulders, self).__init__(parent)
        self._default_segments = 1
        self._default_offset = [0, 9, 0]
        self._default_orient = [0, 1, 0]
        self._init_limb()


class Neck(limb.Limb):
    def __init__(self, parent):
        super(Neck, self).__init__(parent)
        self._default_segments = 1
        self._default_offset = [0, 5, 0]
        self._default_orient = [0, 1, 0]
        self._init_limb()


class Head(limb.Limb):
    def __init__(self, parent):
        super(Head, self).__init__(parent)
        self._default_segments = 4
        self._default_length = 10
        self._default_offset = [0, 9, 0]
        self._default_orient = [0, 1, 0]
        self._init_limb()


class Eyes(limb.Limb):
    def __init__(self, parent):
        super(Eyes, self).__init__(parent)
        self._default_segments = 1
        self._default_orient = [0, 1, 0]
        self._limbs_config['parent_item_index'] = 3
        self._init_limb()


class Eye(SidedLimb):
    def __init__(self, parent):
        super(Eye, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 2
        self._default_offset = [5, 0, 5]
        self._default_orient = [0, 0, 1]
        self._limbs_config['radius'] = 2
        # self._limbs_config['parent_item_index'] = 0
        self._init_limb()


class Jaw(limb.Limb):
    def __init__(self, parent):
        super(Jaw, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 5
        self._default_offset = [0, 0, 2]
        self._default_orient = [0, 0, 1]
        self._limbs_config['parent_item_index'] = 1
        self._init_limb()


class Teeth(limb.Limb):
    def __init__(self, parent):
        super(Teeth, self).__init__(parent)
        self._default_segments = 2
        self._default_length = 1
        self._limbs_config['parent_item_index'] = 0
        self._init_limb()


class TeethHigh(Teeth):
    def __init__(self, parent):
        super(TeethHigh, self).__init__(parent)
        self._default_offset = [0, 0, 7]
        self._default_orient = [0, -1, 0]
        self._limbs_config['parent_item_index'] = 2
        self._init_limb()


class TeethLow(Teeth):
    def __init__(self, parent):
        super(TeethLow, self).__init__(parent)
        self._default_offset = [0, 0, 0]
        self._default_orient = [0, 1, 0]
        self._init_limb()


class Clavicle(SidedLimb):
    def __init__(self, parent):
        super(Clavicle, self).__init__(parent)
        # self._side = 'l'
        self._default_segments = 1
        self._default_offset = [2, 4, 0]
        self._default_orient = [1, 0, 0]
        self._init_limb()


class Arm(SidedLimb):
    def __init__(self, parent):
        super(Arm, self).__init__(parent)
        # self._side = 'l'
        self._default_segments = 2
        self._default_length = 15
        self._default_offset = [10, 0, 0]
        self._default_orient = [1, 0, 0]
        self._init_limb()


class Hand(SidedLimb):
    def __init__(self, parent):
        super(Hand, self).__init__(parent)
        # self._side = 'l'
        self._default_segments = 1
        self._default_offset = [20, 0, 0]
        self._default_orient = [1, 0, 0]
        self._init_limb()


class Metacarpal(SidedLimb):
    def __init__(self, parent):
        super(Metacarpal, self).__init__(parent)
        self._init_limb()


class ThumbMetacarpal(Metacarpal):
    def __init__(self, parent):
        super(ThumbMetacarpal, self).__init__(parent)
        self._default_offset = [0, 0, 1]
        self._default_orient = [0, 0, 1]
        self._init_limb()


class IndexMetacarpal(Metacarpal):
    def __init__(self, parent):
        super(IndexMetacarpal, self).__init__(parent)
        self._default_offset = [0.7, 0, 0.7]
        self._init_limb()


class MiddleMetacarpal(Metacarpal):
    def __init__(self, parent):
        super(MiddleMetacarpal, self).__init__(parent)
        self._default_offset = [1, 0, 0]
        self._init_limb()


class RingMetacarpal(Metacarpal):
    def __init__(self, parent):
        super(RingMetacarpal, self).__init__(parent)
        self._default_offset = [0.7, 0, -0.7]
        self._init_limb()


class LittleMetacarpal(Metacarpal):
    def __init__(self, parent):
        super(LittleMetacarpal, self).__init__(parent)
        self._default_offset = [0, 0, -1]
        self._init_limb()


class Finger(SidedLimb):
    def __init__(self, parent):
        super(Finger, self).__init__(parent)
        self._default_segments = 4
        self._default_length = 8
        self._default_offset = [4, 0, 0]
        self._default_orient = [1, 0, 0]
        self._init_limb()


class ThumbFinger(Finger):
    def __init__(self, parent):
        super(ThumbFinger, self).__init__(parent)
        self._default_segments = 3
        self._default_length = 7
        self._default_orient = [0, 0, 1]
        self._default_offset = [0, 0, 2]
        self._init_limb()


class IndexFinger(Finger):
    def __init__(self, parent):
        super(IndexFinger, self).__init__(parent)
        self._default_offset = [4, 0, 1.5]
        self._init_limb()


class MiddleFinger(Finger):
    def __init__(self, parent):
        super(MiddleFinger, self).__init__(parent)
        self._default_length = 8.5
        self._default_offset = [4, 0, 0.25]
        self._init_limb()


class RingFinger(Finger):
    def __init__(self, parent):
        super(RingFinger, self).__init__(parent)
        self._default_offset = [4, 0, -0.65]
        self._init_limb()


class LittleFinger(Finger):
    def __init__(self, parent):
        super(LittleFinger, self).__init__(parent)
        self._default_length = 6
        self._default_offset = [4, 0, -1.75]
        self._init_limb()


class Leg(SidedLimb):
    def __init__(self, parent):
        super(Leg, self).__init__(parent)
        # self._side = 'l'
        self._default_segments = 2
        self._default_length = 22
        self._default_offset = [5, -2.5, 0]
        self._default_orient = [0, -1, 0]
        self._init_limb()


class Foot(SidedLimb):
    def __init__(self, parent):
        super(Foot, self).__init__(parent)
        # self._side = 'l'
        self._default_segments = 1
        self._default_offset = [0, -22, 0]
        self._default_orient = [0, 0, 1]
        self._init_limb()


class Toe(SidedLimb):
    def __init__(self, parent):
        super(Toe, self).__init__(parent)
        # self._side = 'l'
        self._default_segments = 2
        self._default_length = 6
        self._default_offset = [0, 0, 7]
        self._default_orient = [0, 0, 1]
        self._init_limb()


register_limb_type(Root)
register_limb_type(Spine)
register_limb_type(Shoulders)
register_limb_type(Neck)
register_limb_type(Head)
register_limb_type(Clavicle)
register_limb_type(Arm)
register_limb_type(Hand)
register_limb_type(ThumbMetacarpal)
register_limb_type(IndexMetacarpal)
register_limb_type(MiddleMetacarpal)
register_limb_type(RingMetacarpal)
register_limb_type(LittleMetacarpal)
register_limb_type(ThumbFinger)
register_limb_type(IndexFinger)
register_limb_type(MiddleFinger)
register_limb_type(RingFinger)
register_limb_type(LittleFinger)
register_limb_type(Leg)
register_limb_type(Foot)
register_limb_type(Toe)
register_limb_type(Eye)
register_limb_type(Eyes)
register_limb_type(Jaw)
register_limb_type(TeethHigh)
register_limb_type(TeethLow)
