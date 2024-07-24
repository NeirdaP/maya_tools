# NAMESPACE = 'generic02_id1:'
from collections import OrderedDict
from enum import Enum

NAMESPACE = ''

# Project Settings
DEFAULT_SIZE = 1.0
ADULT_SIZE = 1.2
LINEUP_SIZE_ATTR = 'position_anim.lineupSize'

# NAMESPACE = 'generic02_id1:'
# TEETH_ATTR = 'teeth_design'

SIDES = 'lr'

RIG_COMPOUND_GRP = 'generic02|rig_root_grp|rig_compound_grp'
COG_NULL = 'cog_1_null'

COG_HEELS_POS = [0.0, 28.45143699645996, 4.135988712310791]

WIRE_NAME = 'top_wire'

class LimbProp(object):
    def __init__(self, limb: str, props: tuple):
        super().__init__()
        self.limb = limb
        self.props = props

MUSTACHE = ('mustache', ('face001', 'face002', 'face003', 'face005'))
PONYTAIL = ('ponytail', ('haircut022',))
HAIRCUT001 = ('haircut001', ('haircut001',))
HAIRCUT006 = ('haircut006', ('haircut006',))
HAIRCUT006_FIX = ('haircut006_fix', ('haircut006',))
HAIRCUT013_1 = ('haircut013_1', ('haircut013', ))
HAIRCUT013_2 = ('haircut013_2', ('haircut013', ))
HAIRCUT013_3 = ('haircut013_3', ('haircut013', ))
HAIRCUT013_4 = ('haircut013_4', ('haircut013', ))
HAIRCUT013_5 = ('haircut013_5', ('haircut013', ))
HAIRCUT013_6 = ('haircut013_6', ('haircut013', ))
HAIRCUT013_7 = ('haircut013_7', ('haircut013', ))
HAIRCUT013_8 = ('haircut013_8', ('haircut013', ))
HAIRCUT013_9 = ('haircut013_9', ('haircut013', ))
HAIRCUT013_10 = ('haircut013_10', ('haircut013', ))
HAIRCUT013_11 = ('haircut013_11', ('haircut013', ))
HAIRCUT013_12 = ('haircut013_12', ('haircut013', ))
HAIRCUT013_13 = ('haircut013_13', ('haircut013', ))
HAIRCUT013_14 = ('haircut013_14', ('haircut013', ))
HAIRCUT013_15 = ('haircut013_15', ('haircut013', ))
HAIRCUT013_16 = ('haircut013_16', ('haircut013', ))
HAIRCUT013_17 = ('haircut013_17', ('haircut013', ))
HAIRCUT013_18 = ('haircut013_18', ('haircut013', ))
HAIRCUT013_19 = ('haircut013_19', ('haircut013', ))
HAIRCUT013_20 = ('haircut013_20', ('haircut013', ))
HAIRCUT013_21 = ('haircut013_21', ('haircut013', ))
HAIRCUT013_22 = ('haircut013_22', ('haircut013', ))
HAIRCUT013_FIX = ('haircut_013_fix', ('haircut013',))
HAIRCUT014 = ('haircut014', ('haircut014',))
HAIRCUT020 = ('haircut020', ('haircut020', ))
HAIRCUT020_FIX = ('haircut020_fix', ('haircut020', ))
HAIRCUT022 = ('haircut022', ('haircut022', ))
HAIRCUT032 = ('haircut032', ('haircut032', ))
CHIGNON = ('chignon', ('haircut017', 'haircut008'))
EARRINGS = ('earrings', ('faceAccessory007', 'faceAccessory008',))
HOOD = ('hood', ('top010',))
HOOD_FIX = ('hood_fix', ('top010',))
BELTFRONT = ('beltfront', ('accessory006',))
BELTBACK = ('beltback', ('accessory006',))
BELT = ('belt', ('accessory006',))
POCKET_FIX = ('pocket_fix', ('top010',))
POCKET = ('pocket', ('top010',))
STRAND = ('strand', ('unknown',))
LITTLEWICK = ('littlewick', ('unknown',))
TALLWICK = ('tallwick', ('unknown',))
HEADWEAR = ('headwear', ('unknown',))
PIGTAIL = ('pigtail', ('haircut023',))
FACEACCESSORY001 = ('faceAccessory001', ('faceAccessory001',))
FACEACCESSORY005 = ('faceAccessory005', ('faceAccessory005',))
FACEACCESSORY010 = ('faceAccessory010', ('faceAccessory010',))
FACEACCESSORY011 = ('faceAccessory011', ('faceAccessory011',))
FACEACCESSORY012 = ('faceAccessory012', ('faceAccessory012',))
FACEACCESSORY017 = ('faceAccessory017', ('faceAccessory017',))
SKIRT = ('skirt', ('bottom004','layerTop005'))
SKIRTBACK = ('skirtback', ('bottom004', 'layerTop005'))
SKIRTFRONT = ('skirtfront', ('bottom004', 'layerTop005'))
SKIRTFIX = ('skirtfix', ('bottom004', 'layerTop005'))
ANNEAU_ACCESSORY002 = ('anneau_accessory002', ('accessory002', ))


LIMB_TO_PROP = OrderedDict([
    MUSTACHE,
    PONYTAIL,
    HAIRCUT001,
    HAIRCUT006, HAIRCUT006_FIX,
    HAIRCUT013_1, HAIRCUT013_2, HAIRCUT013_3, HAIRCUT013_4, HAIRCUT013_5,
    HAIRCUT013_6, HAIRCUT013_7, HAIRCUT013_8, HAIRCUT013_9, HAIRCUT013_10,
    HAIRCUT013_11, HAIRCUT013_12, HAIRCUT013_13, HAIRCUT013_14, HAIRCUT013_15,
    HAIRCUT013_16, HAIRCUT013_17, HAIRCUT013_18, HAIRCUT013_19, HAIRCUT013_20,
    HAIRCUT013_21, HAIRCUT013_22, HAIRCUT013_FIX,
    HAIRCUT014,
    HAIRCUT020, HAIRCUT020_FIX,
    HAIRCUT022,
    HAIRCUT032,
    CHIGNON,
    EARRINGS,
    HOOD, HOOD_FIX,
    BELTFRONT, BELTBACK, BELT,
    POCKET_FIX, POCKET, STRAND,
    LITTLEWICK, TALLWICK,
    HEADWEAR,
    PIGTAIL,
    FACEACCESSORY001, FACEACCESSORY005, FACEACCESSORY010, FACEACCESSORY011,
    FACEACCESSORY012, FACEACCESSORY017,
    SKIRT, SKIRTBACK, SKIRTFRONT, SKIRTFIX,
    ANNEAU_ACCESSORY002])


HEELS_PROPS = ('shoes002', )

ADULT_TEETH = 'adult'

ASSET_NAME_TO_TEETH = {
    'bernard': ('bernard', 'bernard002', 'bernard003', 'bernard004',
                'bernard005', 'bernard006', 'bernard007', 'bernard008',
                'bernard009', 'bernard010', 'bernard011', 'bernard012',
                'bernard013', 'bernard014', ),
    'discarded': ('',),
    'kid': ('',),
    'mono_discarded': ('',)
}


class JobsTags:
    ADULT = 'adult'
    MUSTACHE = 'mustache'
    HEELS = 'heels'
    WOMAN_LIPS = 'woman_lips'
