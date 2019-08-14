import maya.cmds
import logging
import pprint
from supa.tools.lib.py_tools.maya import axes, shapes as maya_shapes
from supa.tools.lib.py_tools.rigging import create_placed_item, rig_tools
reload(maya_shapes)
reload(axes)
reload(create_placed_item)
reload(rig_tools)

SPACE = ' ' * 4


def get_sided_points_from_ffd(lattice_transform, axis=(1, 0, 0)):
    logger = logging.getLogger('get_sided_points_from_ffd')
    logger.setLevel(logging.INFO)

    maya.cmds.undoInfo(openChunk=True)

    logger.debug("lattice_transform: {}".format(lattice_transform))
    logger.debug("axis: {}".format(axis))

    lattice_shapes = maya.cmds.listRelatives(
        lattice_transform, shapes=True, type='lattice')
    if not lattice_shapes:
        raise RuntimeError(
            "No shape could be found from lattice_transform '{}'".format(
                lattice_transform))

    logger.debug("lattice_shapes ({}):".format(len(lattice_shapes)))
    points = {}
    points['l'] = []
    points['r'] = []
    points['c'] = []
    for shape in lattice_shapes:
        logger.debug('{}- {}'.format(SPACE, shape))
        # Get lattice points
        lattice_points = maya_shapes.get_atomic_components([shape])
        if lattice_points:
            logger.debug(
                "{}lattice_points ({}): {}".format(
                    SPACE * 2, len(lattice_points), lattice_points))
            for lattice_point in lattice_points:
                logger.debug('{}{}'.format(SPACE * 3, lattice_point))
        ffd_relatives = set(
            maya.cmds.listConnections(lattice_shapes, type='ffd'))
        ffd_relatives = list(ffd_relatives)
        logger.debug('ffd_relatives: {}'.format(ffd_relatives))

        divisions = []
        for channel in 'ust':
            divisions.append(
                maya.cmds.getAttr('{}.{}Divisions'.format(shape, channel)))
        logger.debug("divisions: {}:".format(divisions))

        # Get Axis Index and Half
        axis_index = 0
        half = 0
        rest = 0
        divisions_amount = 0
        left_half_pattern = ''
        right_half_pattern = ''
        for i, ax in enumerate(axis):
            if ax:
                divisions_amount = divisions[i]
                logger.debug('divisions_amount: {}'.format(divisions_amount))

                half = divisions_amount / 2
                logger.debug('half: {}'.format(half))

                rest = divisions_amount % 2
                logger.debug('rest: {}'.format(rest))

                half_amount = float(divisions_amount - rest) / 2
                logger.debug('half_amount: {}'.format(half_amount))

                first_half_pattern = '[0:{}]'.format(half - rest)
                last_half_pattern = '[{}:{}]'.format(
                    half + rest, divisions_amount)

                axis_index = i

                if ax < 0:
                    left_half_pattern = first_half_pattern
                    right_half_pattern = last_half_pattern
                elif ax > 0:
                    left_half_pattern = last_half_pattern
                    right_half_pattern = first_half_pattern
        logger.debug('axis_index: {}'.format(axis_index))

        settings = (
            (left_half_pattern, 'l'),
            (right_half_pattern, 'r'),
        )
        # Get Axis Pattern
        left_points = []
        right_points = []
        for side_pattern, side_prefix in settings:
            logger.debug('{}side: {}'.format(SPACE, side_prefix))
            axis_pattern = ''
            for i, value in enumerate('***'):
                if i == axis_index:
                    axis_pattern += side_pattern
                else:
                    axis_pattern += '[{}]'.format(value)
            logger.debug('{}axis_pattern: {}'.format(SPACE * 2, axis_pattern))

            half_pattern = ('{}.pt{}'.format(shape, axis_pattern))
            logger.debug('{}half_pattern: {}'.format(SPACE * 2, half_pattern))

            logger.debug(
                '{}maya.cmds.ls({}, r=True)'.format(SPACE * 2, half_pattern))
            side_points = maya.cmds.ls(half_pattern, flatten=True)
            if not side_points:
                raise RuntimeError('Unable to find side_points from pattern.')
            logger.debug('{}side_points:'.format(SPACE * 2))
            for point in side_points:
                logger.debug('{}{}'.format(SPACE * 3, point))
            if side_prefix == 'l':
                left_points = list(side_points)
            elif side_prefix == 'r':
                right_points = list(side_points)

        logger.debug('left_points:')
        for point in left_points:
            logger.debug('{}{}'.format(SPACE, point))

        logger.debug('right_points:')
        for point in right_points:
            logger.debug('{}{}'.format(SPACE, point))

        for point in lattice_points:
            if point in left_points:
                points['l'].append(point)
            elif point in right_points:
                points['r'].append(point)
            else:
                points['c'].append(point)

    maya.cmds.undoInfo(closeChunk=True)

    return points


def create_sided_joints_from_ffd(lattice_transform, axis=(1, 0, 0)):
    logger = logging.getLogger('create_sized_joints_from_ffd')
    logger.setLevel(logging.INFO)

    maya.cmds.undoInfo(openChunk=True)

    lattice_points = get_sided_points_from_ffd(lattice_transform, axis=axis)

    # Create sided joints
    sided_joints = {}

    # Create Root joint -----------------------------------------------------
    center_points = lattice_points.get('c')
    logger.debug('center_points')

    lattice_transform_short = lattice_transform.split('|')[-1]
    orientation = maya.cmds.xform(lattice_transform, q=True, ws=True, ro=True)
    root_joint = create_placed_item.create_placed_item(
        center_points, transform_type='joint', aim=[], up=[], local_axis=True,
        name='c_{}_root_jnt'.format(lattice_transform_short), suffix='')
    maya.cmds.xform(root_joint, ws=True, ro=orientation)
    sided_joints['root'] = root_joint
    # --------------------------------------------------------------------------

    c_count = 0
    l_count = 0
    r_count = 0

    sided_joints['l'] = []
    sided_joints['c'] = []
    sided_joints['r'] = []
    for side_prefix, points in lattice_points.iteritems():
        count = ''
        for point in points:
            logger.debug('{}point: {}'.format(SPACE, point))
            if side_prefix == 'l':
                l_count += 1
                count = str(l_count)
            elif side_prefix == 'r':
                r_count += 1
                count = str(r_count)
            else:
                c_count += 1
                count = str(c_count)

            logger.debug('{}side_prefix: {}'.format(SPACE * 2, side_prefix))
            logger.debug('{}count: {}'.format(SPACE * 2, count))

            position = maya.cmds.xform(point, q=True, ws=True, t=True)
            orientation = maya.cmds.xform(
                lattice_transform, q=True, ws=True, ro=True)
            maya.cmds.select(cl=True)
            joint = maya.cmds.joint(
                p=position, name='_'.join(
                    (side_prefix, lattice_transform_short, count, 'skin')))
            maya.cmds.xform(joint, ro=orientation, ws=True)
            axes.show_local_axes(joint)
            sided_joints[side_prefix].append(joint)

    pprint.pprint(sided_joints)

    maya.cmds.undoInfo(closeChunk=True)

    return sided_joints


def rig_ffd(
        lattice_transform,
        axis=(1, 0, 0),
        shape_aspect='sphere',
        add_nulls=True,
        auto_skin=True,
        auto_rig=False):
    '''
    Function that Creates joints (parented to optional nulls) on each lattice
    point of the given ffd lattice and binds the lattice to theses joints.
    '''
    logger = logging.getLogger('run')
    logger.setLevel(logging.INFO)

    maya.cmds.undoInfo(openChunk=True)
    # Create Sided Joints -----------------------------------------------------
    sided_joints = create_sided_joints_from_ffd(lattice_transform, axis=axis)

    # Get root
    root_joint = sided_joints.get('root')
    root_matrix = maya.cmds.xform(root_joint, q=True, ws=True, matrix=True)
    if add_nulls:
        root_null, root_joint = rig_tools.add_null(root_joint)
        logger.debug('root_null: {}'.format(root_null))
    del sided_joints['root']

    # Create Null and parent Groups for the Joints ----------------------------
    for side_prefix, joints in sided_joints.iteritems():
        nulls = []
        if add_nulls:
            for joint in joints:
                null, joint = rig_tools.add_null(joint)
                nulls.append(null)

        lattice_transform_short = lattice_transform.split('|')[-1]
        parent_name = '_'.join(
            (side_prefix, lattice_transform_short, 'skin', 'grp'))
        if not maya.cmds.objExists(parent_name):
            parent_group = maya.cmds.createNode('transform', name=parent_name)
            maya.cmds.xform(parent_group, ws=True, matrix=root_matrix)
            maya.cmds.parent(parent_group, root_joint)
        else:
            parent_group = parent_name

        if nulls:
            maya.cmds.parent(nulls, parent_group)
        else:
            maya.cmds.parent(joints, parent_group)
            for joint in joints:
                logger.debug("{}Resetting joint '{}'...".format(SPACE, joint))
                for channel in ('r', 'jo'):
                    for axis in 'xyz':
                        attr = '{}.{}{}'.format(joint, channel, axis)
                        logger.debug("{}- {}".format(SPACE * 2, attr))
                        maya.cmds.setAttr(attr, 0)

    # --------------------------------------------------------------------------

    # Get joints list ---------------------------------------------------------
    joints = []
    for side_joints in sided_joints.values():
        joints.extend(side_joints)

    logger.debug('joints:')
    for joint in joints:
        logger.debug('{}- {}'.format(SPACE, joint))
    # --------------------------------------------------------------------------

    if auto_skin:
        # Skin joints to the lattice ------------------------------------------
        maya.cmds.skinCluster(joints, lattice_transform, tsb=True)
        # ----------------------------------------------------------------------

    maya.cmds.undoInfo(closeChunk=True)

    joints.insert(0, root_joint)

    return joints
