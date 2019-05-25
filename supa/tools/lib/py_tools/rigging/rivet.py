import maya.mel
import logging
from supa.tools.lib.py_tools import supa_math
from supa.tools.lib.py_tools.maya import shapes as maya_shapes
from supa.tools.lib.py_tools.rigging import create
reload(supa_math)
reload(shapes)
reload(create)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

# am_path = maya.mel.eval('amPath()')
# LOGGER.debug('am_path: {}'.format(am_path))
SPACE = ' ' * 4
# maya.mel.eval('source "{}/librairies/amCreate_lib.mel"'.format(am_path))


def check_input():
    selected_edges = maya.cmds.filterExpand(sm=32)
    if not selected_edges:
        return False
    if len(selected_edges) > 1:
        return True


def dist(item1, item2):
    return supa_math.get_distance_between_positions(
        maya.cmds.xform(item1, q=True, ws=True, t=True),
        maya.cmds.xform(item2, q=True, ws=True, t=True))


def rivet(
        edges,
        transform_type='transform',
        shape_type='locator',
        shape_preset=None,
        shape_direction=None,
        item_ref_position='',
        check_twist=True,
        name='new',
):
    logger = logging.getLogger('rivet')
    logger.setLevel(logging.DEBUG)

    if len(edges) != 2:
        raise RuntimeError('Please provide 2 edges.')

    base_name = '_'.join([name, 'rivet'])
    # Create nodes
    nodes = []
    node_types = ('loft', 'pointOnSurfaceInfo')
    for node_type in node_types:
        node_name = '_'.join([base_name, node_type])
        nodes.append(maya.cmds.createNode(node_type, name=node_name))
    loft, pointOnSurfaceInfo = nodes

    # set loft attributes
    maya.cmds.setAttr('{}.ic'.format(loft), s=2)
    for attr in ('u', 'rsn'):
        maya.cmds.setAttr('{}.{}'.format(loft, attr), True)

    l_cvs = []
    tmp_curves = []
    for i, edge in enumerate(edges):
        # Get transform name from edge name
        item_name = edge.split('.')[0]

        edge_digits = [
            int(s) for s in edge.split('[')[-1].split(']') if s.isdigit()]
        if len(edge_digits) != 1:
            raise RuntimeError(
                'More than one index has been detected from edge {}.'.format(
                    edge))
        edge_index = edge_digits[0]
        logger.debug('{}edge_index: {}'.format(SPACE * 2, edge_index))

        # Create curveFromMeshEdge node
        node_type = 'curveFromMeshEdge'
        node_name = '{}_{}_{}'.format(base_name, i, node_type)
        curveFromMeshEdge = maya.cmds.createNode(node_type, name=node_name)

        # Set curveFromMeshEdge attributes
        for attr, value in zip(('ihi', 'ei[0]'), (1, edge_index)):
            maya.cmds.setAttr('{}.{}'.format(curveFromMeshEdge, attr), value)
        maya.cmds.connectAttr(
            '{}.w'.format(item_name), '{}.im'.format(curveFromMeshEdge))

        output_node = curveFromMeshEdge
        if check_twist:
            logger.debug('{}checking twist...'.format(SPACE * 3))
            curve = maya.cmds.curve(
                d=1,
                p=[(0, 0, 0), (0, 1, 0)],
                name='{}_{}_{}'.format(base_name, i, 'crv'))
            logger.debug('{}curve: {}'.format(SPACE * 3, curve))
            shapes = maya.cmds.listRelatives(curve, shapes=True)
            cvs = []
            for shape in shapes:
                logger.debug('{}- {}'.format(SPACE * 4, shape))
                maya.cmds.connectAttr(
                    '{}.oc'.format(curveFromMeshEdge), '{}.cr'.format(shape))
                cvs = maya.cmds.ls('{}.cv[*]'.format(shape), fl=True, sn=True)

                if not cvs:
                    raise RuntimeError(
                        'No Cv could be found from curveShape {}'.format(
                            shape))
                logger.debug('{}cvs:'.format(SPACE * 5))
                for cv in cvs:
                    logger.debug('{}- {}'.format(SPACE * 6, cv))
            if l_cvs:
                twist = False
                for j in range(2):
                    side_cvs = (cvs[j], cvs[1 - j])
                    diag_cvs = (cvs[j], l_cvs[j])
                    side_length = dist(*side_cvs)
                    logger.debug(
                        '{}side {} ({}) length: {}'.format(
                            SPACE * 7, j, side_cvs, side_length))

                    diagonal_length = dist(cvs[j], l_cvs[j])
                    logger.debug(
                        '{}diag {} ({}) length: {}'.format(
                            SPACE * 7,
                            j,
                            diag_cvs,
                            diagonal_length))

                    if side_length > diagonal_length:
                        logger.debug(
                            '{}side {}: dist({} > {})'.format(
                                SPACE * 8, j, cvs[j], l_cvs[j]))
                        logger.warning(
                            "{}Side {} ({}) is longer than diagonal {} ({}) "
                            "which may result in a twisted loft. Reversing "
                            "curve's direction".format(
                                SPACE * 8, j, side_length, j, diagonal_length))
                        twist = True
                if twist:
                    node_type = 'reverseCurve'
                    reverseCurve = maya.cmds.createNode(
                        node_type, name='_'.join([base_name, node_type]))
                    maya.cmds.connectAttr(
                        '{}.oc'.format(curveFromMeshEdge),
                        '{}.ic'.format(reverseCurve))
                    output_node = reverseCurve
            else:
                l_cvs = list(cvs)
            tmp_curves.append(curve)
        maya.cmds.connectAttr(
            '{}.oc'.format(output_node), '{}.ic[{}]'.format(loft, i))

    if tmp_curves:
        maya.cmds.select(clear=True)
        # maya.cmds.delete(tmp_curves)

    rivet_item = create.items(
        transform_type=transform_type,
        shape_type=shape_type,
        shape_preset=shape_preset,
        shape_direction=shape_direction,
        name=base_name)[0]

    node_type = 'aimConstraint'
    aimConstraint = maya.cmds.createNode(
        node_type, p=rivet_item, name='_'.join([base_name, node_type]))
    maya.cmds.setAttr('{}.tg[0].tw'.format(aimConstraint), 1)
    for attr, value in (('a', (0, 1, 0)), ('u', (0, 0, 1))):
        maya.cmds.setAttr(
            '{}.{}'.format(aimConstraint, attr), *value, type='double3')

    for axis in 'xyz':
        for channel in 'trs':
            maya.cmds.setAttr(
                '{}.{}{}'.format(aimConstraint, channel, axis), k=False)
        maya.cmds.connectAttr(
            '{}.cr{}'.format(aimConstraint, axis),
            '{}.r{}'.format(rivet_item, axis))

    # Set pointOnSurfaceInfo attributes
    maya.cmds.connectAttr(
        '{}.os'.format(loft), '{}.is'.format(pointOnSurfaceInfo))

    maya.cmds.connectAttr(
        '{}.position'.format(pointOnSurfaceInfo),
        '{}.translate'.format(rivet_item))
    default_value = .5
    settings_dict = {
        'parameterU': default_value,
        'parameterV': default_value,
        'turnOnPercentage': 1,
    }
    if item_ref_position:
        u_value, v_value = maya_shapes.get_geometry_nearest_uv(
            input_geometry=loft,
            item_ref_position=item_ref_position)
        settings_dict = {
            'parameterU': u_value,
            'parameterV': v_value,
            'turnOnPercentage': 0,
        }
    logger.debug('{}settings_dict: {}'.format(SPACE, settings_dict))
    for key, value in settings_dict.iteritems():
        maya.cmds.setAttr('{}.{}'.format(pointOnSurfaceInfo, key), value)
    for source, destination in (('n', 'tg[0].tt'), ('tv', 'wu')):
        maya.cmds.connectAttr(
            '{}.{}'.format(pointOnSurfaceInfo, source),
            '{}.{}'.format(aimConstraint, destination))

    maya.cmds.select(rivet_item, replace=True)

    # if item_ref_position:
    #     logger.debug(
    #         'Trying to match item_ref_position: {}...'
    #         .format(item_ref_position))

    #     # Get pointOnSurfaceInfo node
    #     point_on_surface_info_node = None
    #     rivet_connections = maya.cmds.listConnections(rivet)
    #     logger.info('rivet_connections:')
    #     for connection in rivet_connections:
    #         logger.info('    {}'.format(connection))
    #         if maya.cmds.objectType(connection, isType='pointOnSurfaceInfo'):
    #             point_on_surface_info_node = connection

    #     logger.info(
    #         'point_on_surface_info_node: {}'
    #         .format(point_on_surface_info_node))

    #     if point_on_surface_info_node:
    #         # get rivet geometry
    #         rivet_geo = None
    #         point_info_node_connections = maya.cmds.listConnections(
    #             point_on_surface_info_node)
    #         for connection in point_info_node_connections:
    #             logger.info('    {}'.format(connection))
    #             if maya.cmds.objectType(connection, isType='loft'):
    #                 rivet_geo = connection

    #         if rivet_geo:
    #             u_value, v_value = shapes.get_geometry_nearest_uv(
    #                 input_geometry=rivet_geo,
    #                 item_ref_position=item_ref_position)

    #             setting_array = [
    #                 ('parameterU', u_value),
    #                 ('parameterV', v_value),
    #                 ('turnOnPercentage', 0),
    #             ]
    #             for attr, value in setting_array:
    #                 maya.cmds.setAttr(
    #                     '{}.{}'.format(point_on_surface_info_node, attr),
    #                     value)

    return rivet_item


def create_rivet(edges, name, item_ref_position=None):
    maya.cmds.undoInfo(openChunk=True)
    logger = logging.getLogger('{}.create_rivet'.format(__name__))
    logger.debug('edges: {}'.format(edges))

    logger.debug('name: {}'.format(name))
    if not name:
        logger.error('Given name is empty!')
        return False

    logger.debug('Selecting edges...')
    maya.cmds.select(edges, replace=True)

    logger.debug('Creating rivet...(Not Implemented yet.)')
    rivet = None
    # rivet = maya.mel.eval('amRivet("{}_rivet")'.format(name))
    logger.debug('rivet: {}'.format(rivet))

    if item_ref_position:
        logger.debug(
            'Trying to match item_ref_position: {}...'
            .format(item_ref_position))

        # Get pointOnSurfaceInfo node
        point_on_surface_info_node = None
        rivet_connections = maya.cmds.listConnections(rivet)
        logger.info('rivet_connections:')
        for connection in rivet_connections:
            logger.info('    {}'.format(connection))
            if maya.cmds.objectType(connection, isType='pointOnSurfaceInfo'):
                point_on_surface_info_node = connection

        logger.info(
            'point_on_surface_info_node: {}'
            .format(point_on_surface_info_node))

        if point_on_surface_info_node:
            # get rivet geometry
            rivet_geo = None
            point_info_node_connections = maya.cmds.listConnections(
                point_on_surface_info_node)
            for connection in point_info_node_connections:
                logger.info('    {}'.format(connection))
                if maya.cmds.objectType(connection, isType='loft'):
                    rivet_geo = connection

            if rivet_geo:
                u_value, v_value = maya.shapes.get_geometry_nearest_uv(
                    input_geometry=rivet_geo,
                    item_ref_position=item_ref_position)

                setting_array = [
                    ('parameterU', u_value),
                    ('parameterV', v_value),
                    ('turnOnPercentage', 0),
                ]
                for attr, value in setting_array:
                    maya.cmds.setAttr(
                        '{}.{}'.format(point_on_surface_info_node, attr),
                        value)

    maya.cmds.undoInfo(closeChunk=True)

    return rivet
