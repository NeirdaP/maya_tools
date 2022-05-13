from . import lib
from supa.lib.py_tools.features.pymonk.body_limbs import *
from supa.lib.py_tools.features.pymonk.facial_limbs import *

def register_limb_type(limb_type):
    """Register given limb_type into _LIMB_TYPES gobal variable."""
    lib.register_limb_type(limb_type._get_type(), limb_type)


def is_valid_type(limb_type):
    """Return True if provided limb_type is valid and False otherwise."""
    return limb_type in lib.get('LIMB_TYPES')


def get_limb_types():
    return lib.get('LIMB_TYPES').keys()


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