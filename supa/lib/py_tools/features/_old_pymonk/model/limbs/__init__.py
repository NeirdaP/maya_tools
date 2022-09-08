# from . import lib
from .body_limbs import *
from .facial_limbs import *

"""pymonk package."""
print(('[package] {}'.format(__name__)))

# from smks_core.logging import LOGGER
# import copy

# LIB_INSTANCE = lib.Lib()

_LIMB_TYPES = {}


def register_limb_type(limb_type):
    """Register given limb_type into _LIMB_TYPES gobal variable."""
    class_type = limb_type._get_type()
    _LIMB_TYPES.update({class_type: limb_type})


def is_valid_type(limb_type):
    """Return True if provided limb_type is valid and False otherwise."""
    return limb_type in _LIMB_TYPES


def get_limb_types():
    return list(_LIMB_TYPES.keys())


# def get(data):
#     lib_dict = LIB_INSTANCE.__dict__
#     LOGGER.debug('lib_dict: {}'.format(lib_dict))
#     lib_data = lib_dict.get(data)
#     LOGGER.debug('lib_data: {}'.format(lib_data))
#     return copy.deepcopy(lib_data)


# def get_limb_type(limb_type):
#     return get('LIMB_TYPES').get(limb_type)


# def get_item_dict(item_type):
#     items_dict = get('ITEMS_DICT')
#     if item_type not in items_dict:
#         raise RuntimeError(
#             "There is no definition of item_type '{}' in Lib.ITEMS_DICT"
#             .format(item_type))
#     return items_dict.get(item_type)


register_limb_type(Root)
register_limb_type(Spine)
register_limb_type(Shoulders)
register_limb_type(Neck)
register_limb_type(Head)
register_limb_type(Clavicle)
register_limb_type(Arm)
register_limb_type(Hand)
# register_limb_type(ThumbMetacarpal)
# register_limb_type(IndexMetacarpal)
# register_limb_type(MiddleMetacarpal)
# register_limb_type(RingMetacarpal)
# register_limb_type(LittleMetacarpal)
# register_limb_type(ThumbFinger)
# register_limb_type(IndexFinger)
# register_limb_type(MiddleFinger)
# register_limb_type(RingFinger)
# register_limb_type(LittleFinger)
register_limb_type(Leg)
register_limb_type(Foot)
register_limb_type(Toe)
register_limb_type(Eye)
register_limb_type(Eyes)
register_limb_type(Jaw)
register_limb_type(TeethHigh)
register_limb_type(TeethLow)

register_limb_type(Mouth)
register_limb_type(Nose)
register_limb_type(Nostril)
register_limb_type(Brow)
register_limb_type(Cheek)
register_limb_type(Corner)
register_limb_type(LidHigh)
register_limb_type(LidLow)
