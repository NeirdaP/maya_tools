# NAMESPACE = 'generic02_id1:'
NAMESPACE = ''

# Project Settings
ADULT_SIZE = 1.2
LINEUP_SIZE_ATTR = 'position_anim.lineupSize'

# NAMESPACE = 'generic02_id1:'
# TEETH_ATTR = 'teeth_design'

SIDES = 'lr'

RIG_COMPOUND_GRP = 'generic02|rig_root_grp|rig_compound_grp'


class LimbType:
    MUSTACHE = 'mustache'
    PONYTAIL = 'ponytail'
    HAIRCUT001 = 'haircut001'
    CHIGNON = 'chignon'
    EARRINGS = 'earrings'


LIMB_TO_PROP = {LimbType.MUSTACHE: ('face001',
                                    'face002',
                                    'face003',
                                    'face005'
                                    ),
                LimbType.PONYTAIL: ('haircut006',
                                    'haircut022',
                                    ),
                LimbType.HAIRCUT001: ('haircut001', ),
                LimbType.CHIGNON: ('haircut017', ),
                LimbType.EARRINGS: ('faceAccessory007', 'faceAccessory008', ),

}

HEELS_PROPS = ('shoes002', )


class JobsTags:
    ADULT = 'adult'
    MUSTACHE = 'mustache'
    HEELS = 'heels'
    WOMAN_LIPS = 'woman_lips'
