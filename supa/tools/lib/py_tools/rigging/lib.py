from supa.tools.lib.py_tools.maya import lib
reload(lib)

DEFAULT_TRANSFORM_TYPE = lib.TRANSFORM_TYPES[0]
DEFAULT_DIRECTION = lib.ALL_AXES_VEC[0]
ACTOR_DIRECTION = lib.ALL_AXES_VEC[1]
RIG_MODES = [
    'hierarchy',
    'connection',
    'parentConstraint',
    'pointConstraint',
    'orientConstraint',
    'point and orient'
]
DEFAULT_CONTROLLER = 'Circle'

RESET_ATTR_NAME = 'resetAttr'
NON_RESETABLE_ATTRIBUTE_TYPES = list(lib.MULTI_ATTRIBUTE_TYPES)
NON_RESETABLE_ATTRIBUTE_TYPES.append('string')
