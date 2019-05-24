TRANSFORM_TYPES = ('transform', 'joint')
DEFORMABLE_TYPES = ['nurbsCurve', 'mesh', 'lattice']
SHAPE_TYPES = list(DEFORMABLE_TYPES)
SHAPE_TYPES.extend(('locator',))
IDENTITY = [
    1.0, 0.0, 0.0, 0.0,
    0.0, 1.0, 0.0, 0.0,
    0.0, 0.0, 1.0, 0.0,
    0.0, 0.0, 0.0, 1.0,
]
