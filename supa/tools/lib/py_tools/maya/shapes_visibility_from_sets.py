import maya.cmds
import logging
import traceback


def get_shapes_from_set(set_name):
    '''
    get a list of the shapes
    '''
    logger = logging.getLogger('get_shapes_from_set')
    logger.setLevel(logging.DEBUG)

    item_type = maya.cmds.objectType(set_name)
    if item_type != 'objectSet':
        raise TypeError(
            "Object '{}'  (type: '{}') is not an 'objectSet'!"
            .format(set_name, item_type))

    set_members = maya.cmds.sets(set_name, q=True)
    shapes = []
    if set_members:
        for item in set_members:
            shapes.extend(maya.cmds.listRelatives(item, ad=True, shape=True))

    logger.info('shapes:')
    for shape in shapes:
        logger.info('    - {}'.format(shape))

    return shapes


def display_shape(item, state=False):
    logger = logging.getLogger('get_shapes_from_set')
    logger.setLevel(logging.DEBUG)

    if not item:
        print "Please provide an item to hide"
        return False
    shapes = maya.cmds.listRelatives(item, shapes=True)
    logger.info('shapes: {}'.format(shapes))
    for shape in shapes:
        action = 'Hiding'
        if state:
            action = 'Showing'
        logger.info("{} shape '{}'...".format(action, shape))
        maya.cmds.setAttr('{}.visibility'.format(shape), state)
    return True


def display_shapes(items, state=False):
    if not items:
        print "Please provide at least one item to hide"
        return False
    for item in items:
        display_shape(item=item, state=state)
    return True


def toggle_shapes_from_set_visibility(selected_set=None, state=False):
    maya.cmds.undoInfo(openChunk=True)
    try:
        if not selected_set:
            selected_sets = maya.cmds.ls(sl=True, type='objectSet')
            if not selected_sets:
                print "Please provide a set to hide members shapes"
                return False

        success = True
        for selected_set in selected_sets:
            items = maya.cmds.sets(selected_set, query=True)
            if type(items) in (list, unicode, str):
                success = display_shapes(items=items, state=state)
            else:
                print "Unrecognized items {}".format(items)
        return success
    except Exception:
        traceback.print_exc()
    maya.cmds.undoInfo(closeChunk=True)


def hide_shapes_from_set(selected_set=None):
    return toggle_shapes_from_set_visibility(
        selected_set=selected_set, state=False)


def show_shapes_from_set(selected_set=None):
    return toggle_shapes_from_set_visibility(
        selected_set=selected_set, state=True)
