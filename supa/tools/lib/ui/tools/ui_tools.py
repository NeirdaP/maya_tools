import os
import logging

ICON_EXT = 'png'

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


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


def get_maya_icons_path():
    icons_path = get_icons_path()
    maya_icons_path = os.path.join(icons_path, 'maya')
    return maya_icons_path


def get_generic_icons_path():
    icons_path = get_icons_path()
    maya_icons_path = os.path.join(icons_path, 'generic')
    return maya_icons_path


def get_shape_icons_path():
    icons_path = get_icons_path()
    maya_icons_path = os.path.join(icons_path, 'shape')
    return maya_icons_path


def get_maya_icons():
    return {
        'objectSet': 'out_objectSet.png',
        'nurbsCurve': 'out_nurbsCurve.png',
        'mesh': 'pickGeometryObj.png',
        'lattice': 'out_lattice.png',
        'locator': 'out_locator.png',
        'joint': 'out_joint.png',
        'transform': 'out_transform.png',
        'loops': 'out_dragField',
        'rivet': 'out_locator.png',
        'bind_pose': 'goToBindPose.png',
        'connect_mixamo': 'detachSkin.png',
        'parent': 'parent.png',
        'none': 'Mute_ON.png',
    }


def get_maya_icon(shape):
    # icon_name = '{}.png'.format(shape)
    # icon_path = os.path.join(get_maya_icons_path(), icon_name)
    return os.path.join(
            get_maya_icons_path(), get_maya_icons().get(shape, ''))
    # if not os.path.isfile(icon_path):
    #     LOGGER.debug(
    #         'Wrong file path for icon: {}'.format(icon_path))
    #     icon_path = os.path.join(
    #         get_maya_icons_path(), get_maya_icons().get(shape, ''))
    #     raise RuntimeError(
    #         'Wrong file path for icon ({}): {}'.format(shape, icon_path))
    # return icon_path


def get_shape_icon(shape):
    return os.path.join(get_shape_icons_path(), '.'.join([shape, ICON_EXT]))
    # icon_name = '{}.png'.format(shape)
    # if not os.path.isfile(icon_path):
    #     RuntimeError(
    #         'Wrong file path for icon ({}): {}'.format(shape, icon_path))
    # return icon_path


def get_generic_icon(shape):
    return os.path.join(get_generic_icons_path(), '.'.join([shape, ICON_EXT]))
    # icon_name = '{}.png'.format(shape)
    # if not os.path.isfile(icon_path):
    #     RuntimeError(
    #         'Wrong file path for icon ({}): {}'.format(shape, icon_path))
    # return icon_path


def get_name_from_callback(callback):
    return ' '.join([n.capitalize() for n in callback.__name__.split('_')])


def get_tool_tip(callback):
    tool_tip = callback.__doc__
    if tool_tip:
        tool_tip = tool_tip.strip()
    return tool_tip
