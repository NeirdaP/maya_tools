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


class LimbType:
    MUSTACHE = 'mustache'
    PONYTAIL = 'ponytail'
    PIGTAIL = 'pigtail'
    HAIRCUT001 = 'haircut001'
    HAIRCUT006 = 'haircut006'
    HAIRCUT006_FIX = 'haircut006_fix'
    CHIGNON = 'chignon'
    EARRINGS = 'earrings'
    HOOD = 'hood'
    BELTFRONT = 'beltfront'
    BELTBACK = 'beltback'
    BELT = 'belt'
    LITTLEWICK = 'littlewick'
    TALLWICK = 'tallwick'
    STRAND = 'strand'
    POCKET_FIX = 'pocket_fix'
    POCKET = 'pocket'
    HEADWEAR = 'headwear'
    FACEACCESSORY001 = 'faceAccessory001'
    FACEACCESSORY005 = 'faceAccessory005'
    FACEACCESSORY010 = 'faceAccessory010'
    FACEACCESSORY011 = 'faceAccessory011'
    FACEACCESSORY012 = 'faceAccessory012'
    FACEACCESSORY017 = 'faceAccessory017'
    SKIRT = 'skirt'
    SKIRTBACK = 'skirtback'
    SKIRTFRONT = 'skirtfront'
    SKIRTFIX = 'skirtfix'


LIMB_TO_PROP = OrderedDict([(LimbType.MUSTACHE, ('face001',
                                                 'face002',
                                                 'face003',
                                                 'face005')),
                            (LimbType.PONYTAIL, ('haircut006',
                                                 'haircut022',)),
                            (LimbType.HAIRCUT001, ('haircut001',)),
                            (LimbType.HAIRCUT006, ('haircut006',)),
                            (LimbType.HAIRCUT006_FIX, ('haircut006', )),
                            (LimbType.CHIGNON, ('haircut017', 'haircut008')),
                            (LimbType.EARRINGS, ('faceAccessory007',
                                                 'faceAccessory008',)),
                            (LimbType.HOOD, ('top010',)),
                            (LimbType.BELTFRONT, ('accessory006',)),
                            (LimbType.BELTBACK, ('accessory006',)),
                            (LimbType.BELT, ('accessory006',)),
                            (LimbType.POCKET_FIX, ('top010',)),
                            (LimbType.POCKET, ('top010',)),
                            (LimbType.STRAND, ('unknown',)),
                            (LimbType.LITTLEWICK, ('unknown',)),
                            (LimbType.TALLWICK, ('unknown',)),
                            (LimbType.HEADWEAR, ('unknown',)),
                            (LimbType.PIGTAIL, ('haircut023', )),
                            (LimbType.FACEACCESSORY001, ('faceAccessory001',
                                                         )),
                            (LimbType.FACEACCESSORY005, ('faceAccessory005',
                                                         )),
                            (LimbType.FACEACCESSORY010, ('faceAccessory010',
                                                         )),
                            (LimbType.FACEACCESSORY011, ('faceAccessory011',
                                                         )),
                            (LimbType.FACEACCESSORY012, ('faceAccessory012',
                                                         )),
                            (LimbType.FACEACCESSORY017, ('faceAccessory017',
                                                         )),
                            (LimbType.SKIRT, ('unkown', )),
                            (LimbType.SKIRTBACK, ('unkown', )),
                            (LimbType.SKIRTFRONT, ('unkown', )),
                            (LimbType.SKIRTFIX, ('unkown', )),
                            ])


HEELS_PROPS = ('shoes002', )

ADULT_TEETH = 'adult'

ASSET_NAME_TO_TEETH = {'bernard': ('bernard', ),
                       'discarded': ('', ),
                       'kid': ('', ),
                       'mono_discarded': ('', )}


class JobsTags:
    ADULT = 'adult'
    MUSTACHE = 'mustache'
    HEELS = 'heels'
    WOMAN_LIPS = 'woman_lips'
