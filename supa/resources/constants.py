from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.types.enums import MayaDgType, RigDagType
from smks_core.src.maya.nodes.xforms.enums import MayaXform


RASTER_EXTS = ('png', 'bmp', 'tif', 'tiff', 'gif', 'jpg', 'jpeg')
VECTOR_EXTS = ('svg', 'eps', 'pdf', 'ai', 'dxf')
EXTS = VECTOR_EXTS + RASTER_EXTS


# name match dict for maya icons with nice names
MAYA_ICONS = {MayaDgType.OBJECT_SET: 'out_objectSet',
              MayaShapeType.NURBS_CURVE: 'out_nurbsCurve',
              MayaShapeType.NURBS_SURFACE: 'out_nurbsSurface',
              MayaShapeType.MESH: 'pickGeometryObj',
              MayaShapeType.LATTICE: 'out_lattice',
              MayaShapeType.LOCATOR: 'out_locator',
              MayaXform.JOINT: 'out_joint',
              MayaXform.TRANSFORM: 'out_transform',
              'loops': 'out_dragField',
              RigDagType.RIVET: 'out_locator',
              'bind_pose': 'goToBindPose',
              'connect_mixamo': 'detachSkin',
              'parent': 'parent',
              'none': 'Mute_ON',
              MayaShapeType.CAMERA: 'out_camera',
              'ik_spline': 'out_ikSplineSolver',
              'connection': 'input',
              'hierarchy': 'parent',
              MayaXform.POINT_CONSTRAINT: 'out_pointConstraint',
              MayaXform.ORIENT_CONSTRAINT: 'orientConstraint',
              MayaXform.PARENT_CONSTRAINT: 'parentConstraint',
              'point and orient': 'rotate_M'}
