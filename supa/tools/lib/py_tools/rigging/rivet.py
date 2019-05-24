import maya.mel
import logging
from supa.tools.lib.py_tools import supa_math
from supa.tools.lib.py_tools.maya import shapes
reload(supa_math)
reload(shapes)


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
        transform_type=None,
        shape_type=None,
        shape_preset=None,
        shape_direction=None,
        base_name='new_rivet#',
        check_twist=True):
    logger = logging.getLogger('rivet')
    logger.setLevel(logging.DEBUG)

    if len(edges) != 2:
        raise RuntimeError('Please provide 2 edges.')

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

    # Set pointOnSurfaceInfo attributes
    maya.cmds.setAttr(
        '{}.turnOnPercentage'.format(pointOnSurfaceInfo), 1)
    for parameter in 'UV':
        maya.cmds.setAttr(
            '{}.parameter{}'.format(pointOnSurfaceInfo, parameter), .5)

    maya.cmds.connectAttr(
        '{}.os'.format(loft), '{}.is'.format(pointOnSurfaceInfo))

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
        node_name = '_'.join([base_name, i, node_type])
        curveFromMeshEdge = maya.cmds.createNode(node_type, name=node_name)

        # Set curveFromMeshEdge attributes
        for attr, value in zip(('ihi', 'ei[0]'), (1, edge_index)):
            maya.cmds.setAttr('{}.{}'.format(curveFromMeshEdge, attr), value)
        maya.cmds.connectAttr(
            '{}.w'.format(item_name), '{}.im'.format(curveFromMeshEdge))

        output_node = curveFromMeshEdge
        if check_twist:
            curve = maya.cmds.curve(
                d=1,
                p=[(0, 0, 0), (0, 1, 0)],
                name='_'.join([base_name, i, 'crv']))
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
                [logger.debug('{}- {}'.format(SPACE * 6, cv) for cv in cvs)]
            if l_cvs:
                for j in range(2):
                    if dist(cvs[j], l_cvs[j]) > dist(cvs[j], l_cvs[1 - j]):
                        logger.debug(
                            'side {}: dist({} > {})'.format(
                                j, cvs[j], l_cvs[j]))
                        logger.warning(
                            "Side {} is longer than diagonal {} which may "
                            "result in a twisted loft. Reversing curve's "
                            "direction".format(j, j))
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
            '.oc'.format(output_node), '{}.ic[{}]'.format(loft, i))

    if tmp_curves:
        maya.cmds.select(clear=True)
        maya.cmds.delete(tmp_curves)

    rivet_item = maya.cmds.createNode('joint')
    # rivet_item = create.items(
    #     transform_type=transform_type,
    #     shape_type=shape_type,
    #     shape_preset=shape_preset,
    #     shape_direction=shape_direction,
    #     name=base_name)

    node_type = 'aimConstraint'
    aimConstraint = maya.cmds.createNode(
        node_type, p=rivet_item, name='_'.join([base_name, node_type]))
    maya.cmds.setAttr('{}.tg[0].tw'.format(aimConstraint), 1)
    for attr, value in (('a', (0, 1, 0)), ('u', (0, 0, 1))):
        maya.cmds.setAttr(
            '{}.{}'.format(aimConstraint, attr), value, type='double3')

    for axis in 'xyz':
        for channel in 'trs':
            maya.cmds.setAttr(
                '{}.{}{}'.format(aimConstraint, channel, axis), k=False)
        for channel1, channel2 in ('cr', 'r'):
            maya.cmds.connectAttr(
                '{}.{}{}'.format(aimConstraint, channel1, axis),
                '{}.{}{}'.format(rivet_item, channel2, axis))

    maya.cmds.connectAttr(
        '{}.position'.format(pointOnSurfaceInfo),
        '{}.translate'.format(rivet_item))
    for source, destination in (('n', 'tg[0].tt'), ('tv', 'wu')):
        maya.cmds.connectAttr(
            '{}.{}'.format(pointOnSurfaceInfo, source),
            '{}.{}'.format(aimConstraint, destination))

    maya.cmds.select(rivet_item, replace=True)

    return rivet_item


def create(edges, name, item_ref_position=None):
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
                u_value, v_value = shapes.get_geometry_nearest_uv(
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
