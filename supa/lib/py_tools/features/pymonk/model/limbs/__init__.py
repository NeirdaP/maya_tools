from .root import Root
from .spine import Spine
from .neck import Neck
from .head import Head
from .eye import Eye
# from .arm import Arm
# from .clavicle import Clavicle
# from .hand import Hand
# from .finger import Finger
# from .leg import Leg
# from .foot import Foot
# from .toe import Toe


BODY_LIMB_TYPES = (
    Root,
    Spine,
    Neck,
    Head,
    Eye,
    # Clavicle,
    # Arm,
    # Hand,
    # Finger,
    # Leg,
    # Foot,
    # Toe,
)
FACIAL_LIMB_TYPES = (
    # 'facial_root',
    # 'mouth',
    # 'corner',
    # 'nose',
    # 'nostril',
    # 'brow',
    # 'jaw',
    # 'jaw_retain',
    # 'cheek',
    # 'lid_high',
    # 'lid_low',
    # 'other_facial',
)

LIMB_TYPES = BODY_LIMB_TYPES + FACIAL_LIMB_TYPES
LIMB_TYPE_NAMES = []
LIMB_INSTANCES = {}
for limb_type in LIMB_TYPES:
    limb_type_name = limb_type().name.lower()
    LIMB_TYPE_NAMES.append(limb_type_name)
    LIMB_INSTANCES[limb_type_name] = limb_type
