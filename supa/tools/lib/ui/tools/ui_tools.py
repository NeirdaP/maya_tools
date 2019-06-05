import os
import logging

ICON_EXT = 'png'
SPACE = ' ' * 4


def get_icons_path():
    logger = logging.getLogger('get_icons_path')
    logger.setLevel(logging.INFO)

    current_file_path = os.path.abspath(__file__)
    logger.debug('current_file_path: {}'.format(current_file_path))

    # Get upper directory path twice
    parent_dir_path = os.path.abspath(
        os.path.join(current_file_path, os.pardir, os.pardir))
    logger.debug('parent_dir_path: {}'.format(parent_dir_path))

    icons_path = os.path.join(parent_dir_path, '_icons')
    logger.debug('icons_path: {}'.format(icons_path))
    return icons_path

def get_icon_path(folder, file_name):
    logger = logging.getLogger('get_icon_path')
    logger.setLevel(logging.INFO)
    icon_path = os.path.join(
        get_icons_path(), folder, '.'.join([file_name, ICON_EXT]))
    logger.debug('icon_path: {}'.format(icon_path))
    if not os.path.isfile(icon_path):
        logger.warning('Icon does not exist at path:'.format(icon_path))
        logger.warning('{}{}'.format(SPACE, icon_path))
    return icon_path

def maya_icon_dict():
    return {
        'objectSet': 'out_objectSet',
        'nurbsCurve': 'out_nurbsCurve',
        'mesh': 'pickGeometryObj',
        'lattice': 'out_lattice',
        'locator': 'out_locator',
        'joint': 'out_joint',
        'transform': 'out_transform',
        'loops': 'out_dragField',
        'rivet': 'out_locator',
        'bind_pose': 'goToBindPose',
        'connect_mixamo': 'detachSkin',
        'parent': 'parent',
        'none': 'Mute_ON',
    }


def get_maya_icon(shape):
    return get_icon_path('maya', maya_icon_dict().get(shape, ''))


def get_shape_icon(shape):
    return get_icon_path('shape', shape)


def get_generic_icon(shape):
    return get_icon_path('generic', shape)

def get_icon(shape):
    generic_icon = get_generic_icon(shape)
    shape_icon = get_shape_icon(shape)
    maya_icon = get_maya_icon(shape)
    if generic_icon:
        return generic_icon
    elif shape_icon:
        return shape_icon
    elif maya_icon:
        return maya_icon
    else:
        raise RuntimeError("No icon found for shape '{}'".format(shape))



def get_name_from_callback(callback):
    return ' '.join([n.capitalize() for n in callback.__name__.split('_')])


def get_tool_tip(callback):
    tool_tip = callback.__doc__
    if tool_tip:
        tool_tip = tool_tip.strip()
    return tool_tip
