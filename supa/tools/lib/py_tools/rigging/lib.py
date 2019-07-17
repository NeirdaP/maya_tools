from supa.tools.lib.py_tools.maya import lib
reload(lib)


################ Naming Conventions ############################################
RESET_ATTR_NAME = 'resetAttr'
SKIN_ATTR_NAME = 'skin_dict'
DEFAULT_CAM_NAME = 'supa_cam'


################ Display Conventions ###########################################
DEFAULT_CONTROLLER = 'Circle'
DEFAULT_SIZE = 1.0


################ Type Conventions ##############################################
DEFAULT_TRANSFORM_TYPE = lib.TRANSFORM_TYPES[0]
NON_RESETABLE_ATTRIBUTE_TYPES = list(lib.MULTI_ATTRIBUTE_TYPES)
NON_RESETABLE_ATTRIBUTE_TYPES.append('string')


################ Orientation Conventions #######################################
DEFAULT_DIRECTION = lib.ALL_AXES_VEC[0]
ACTOR_DIRECTION = lib.ALL_AXES_VEC[1]


################ Rigging Conventions ###########################################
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
    'rivet': 'rivet'}
