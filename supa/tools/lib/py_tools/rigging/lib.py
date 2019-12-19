"""Rigging Lib."""
from supa.tools.lib.py_tools.maya import lib

################ Rigging Conventions ###########################################
SIDE_INDEX = 0

RIG_MODES = [
    'hierarchy',
    'connection',
    'parentConstraint',
    'pointConstraint',
    'orientConstraint',
    'point and orient'
]

TYPE_SUFFIXES = {
    'locator': 'loc',
    'joint': 'skin',
    'transform': 'null',
    'rivet': 'rivet',
    'setRange': 'setRange',
    'multDoubleLinear': 'mult',
    'multiplyDivide': 'md',
    'addDoubleLinear': 'add',
}

SIDES = 'lrc'
DEFAULT_COLOR = 'yellow'
COLORS = {
    'l': 'blue',
    'r': 'red',
    'c': DEFAULT_COLOR,
    'special': 'green'
}
COLOR_SPECIALS = (
    '_root_',
    '_head_'
)


#  ____  _____ _____ _   _   _ _   _____  __     ___    _    _   _ _____ ____
# |  _ \| ____|  ___/ \ | | | | | |_   _| \ \   / / \  | |  | | | | ____/ ___|
# | | | |  _| | |_ / _ \| | | | |   | |    \ \ / / _ \ | |  | | | |  _| \___ \
# | |_| | |___|  _/ ___ \ |_| | |___| |     \ V / ___ \| |__| |_| | |___ ___) |
# |____/|_____|_|/_/   \_\___/|_____|_|      \_/_/   \_\_____\___/|_____|____/

################ Rigging Conventions ###########################################
DEFAULT_RIG_MODE = str(RIG_MODES[0])
DEFAULT_FFD_RIG_MODE = str(RIG_MODES[1])

################ Orientation Conventions #######################################
DEFAULT_DIRECTION = lib.ALL_AXES_VEC[0]
ACTOR_DIRECTION = lib.ALL_AXES_VEC[1]

################ Type Conventions ##############################################
DEFAULT_TRANSFORM_TYPE = lib.TRANSFORM_TYPES[0]
NON_RESETABLE_ATTRIBUTE_TYPES = list(lib.MULTI_ATTRIBUTE_TYPES)
NON_RESETABLE_ATTRIBUTE_TYPES.append('string')

################ Display Conventions ###########################################
DEFAULT_CONTROLLER = 'Circle'
DEFAULT_FFD_CONTROLLER = 'Sphere'
DEFAULT_SIZE = 1.0
DEFAULT_AUTO_COLOR_STATE = True

################ Naming Conventions ############################################
RESET_ATTR_NAME = 'resetAttr'
SKIN_ATTR_NAME = 'skin_dict'
DEFAULT_CAM_NAME = 'supa_cam'
MULT_ATTR = 'mult'
DEFAULT_BLEND_ATTR = 'auto_roll'
