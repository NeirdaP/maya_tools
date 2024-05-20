
# Project Settings
ADULT_SIZE = 1.2
LINEUP_SIZE_ATTR = 'position_anim.lineupSize'

# NAMESPACE = 'generic02_id1:'
# TEETH_ATTR = 'teeth_design'


class LimbType:
    MUSTACHE = 'mustache'
    PONYTAIL = 'ponytail'


LIMB_TO_PROP = {LimbType.MUSTACHE: ('face001',
                                    'face002',
                                    'face003',
                                    'face005'
                                    ),
                LimbType.PONYTAIL: ('haircut006',
                                    'haircut022',
                                    ),
}