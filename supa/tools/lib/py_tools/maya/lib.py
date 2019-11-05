"""Maya Library."""

# TYPES
TRANSFORM_TYPES = ('transform', 'joint')

DEFORMABLE_TYPES = ('nurbsCurve', 'mesh', 'lattice')

SHAPE_TYPES = list(DEFORMABLE_TYPES)
SHAPE_TYPES.extend(['locator', 'camera'])

DEFORMER_TYPES = ('nonLinear')

ANIM_CURVE_TYPES = tuple(
    ['animCurve{}'.format(c) for c in ('TL', 'TU', 'TA', 'TT')])

MULTI_ATTRIBUTE_TYPES = ('double3', 'float3')

IN_TAN_TYPES = ['linear', 'spline', 'clamped', 'flat', 'plateau', 'auto']

OUT_TAN_TYPES = list(IN_TAN_TYPES)
OUT_TAN_TYPES.append('step')

# ATTRIBUTES AND AXES
AXES = tuple('xyz')

CHANNELS = tuple('rgb')

NEG_AXES = ['-' + a for a in AXES]

ALL_AXES = tuple(list(AXES) + list(NEG_AXES))

AXES_VEC = []

NEG_AXES_VEC = []
for i, a in enumerate(AXES):
    str_repr = '{0:03b}'.format(4 >> i)
    axis = tuple([int(x) for x in list(str_repr)])
    neg_axis = tuple([x * -1 for x in axis])
    AXES_VEC.append(axis)
    NEG_AXES_VEC.append(neg_axis)

ALL_AXES_VEC = AXES_VEC + NEG_AXES_VEC

XFORM_ATTRIBUTES = tuple([c + a for c in 'trs' for a in AXES])

# MATRIX IDENTITY
IDENTITY = [
    1.0, 0.0, 0.0, 0.0,
    0.0, 1.0, 0.0, 0.0,
    0.0, 0.0, 1.0, 0.0,
    0.0, 0.0, 0.0, 1.0
]

DEFAULT_SCALE = (1,) * 3

ROOT_NS = ':'

SHARED_REF_NODE = 'sharedReferenceNode'
