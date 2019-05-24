import maya.mel
import logging
from supa.tools.lib.py_tools.maya import shapes
reload(shapes)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

am_path = maya.mel.eval('amPath()')
LOGGER.debug('am_path: {}'.format(am_path))
# maya.mel.eval('source "{}/librairies/amCreate_lib.mel"'.format(am_path))


def check_input():
    selected_edges = maya.cmds.filterExpand(sm=32)
    if not selected_edges:
        return False
    if len(selected_edges) > 1:
        return True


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
