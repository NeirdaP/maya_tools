import logging
import maya.cmds
from supa_python.maya import shapes as supa_shapes
from supa_python.maya import selection
reload(supa_shapes)
reload(selection)

SPACE = ' ' * 4
LOGGER = logging.getLogger('|')
LOGGER.setLevel(logging.INFO)


def get_type_objects_from_selected(object_type, full_scene=False):
    '''
    Returns a list of transform with shapes of type 'object_type'
    '''
    logger = logging.getLogger('get_type_objects_from_selected')
    logger.setLevel(logging.DEBUG)

    LOGGER.debug('Getting objects of type {}...'.format(object_type))
    LOGGER.debug('full_scene set to: {}'.format(full_scene))

    selected_items = selection.get_selected_items()
    if not selected_items:
        if full_scene:
            return maya.cmds.ls(type=object_type)
        else:
            return []

    items_of_type = []
    deform_types = supa_shapes.SHAPE_TYPES
    logger.debug('deform_types: {}'.format(deform_types))
    logger.debug('Filtering {} items...'.format(len(selected_items)))
    for item in selected_items:
        logger.debug('{}- item: {}'.format(SPACE, item))
        if maya.cmds.objectType(item) == object_type:
            transform = maya.cmds.listRelatives(item, p=True)
            if object_type in deform_types:
                items_of_type.append(transform)
            else:
                items_of_type.append(item)
        elif maya.cmds.objectType(item) == 'transform':
            shapes = maya.cmds.listRelatives(item, shapes=True)
            if shapes:
                for shape in shapes:
                    if maya.cmds.objectType(shape) == object_type:
                        if item not in items_of_type:
                            items_of_type.append(item)

    logger.debug('items_of_type: {}'.format(items_of_type))
    return items_of_type


def get_selected_curves():
    return get_type_objects_from_selected('nurbsCurve')
