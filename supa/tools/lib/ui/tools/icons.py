import os
import logging

RASTER_EXTS = ('png', 'bmp', 'tif', 'gif', 'jpg')
VECTOR_EXTS = ('svg', 'eps', 'pdf', 'ai', 'dxf')
DEFAULT_EXT = RASTER_EXTS[0]

MAYA_ICONS = {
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
SPACE = ' ' * 4


def get_root_path():
    logger = logging.getLogger('get_root_path')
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


def check_icon_path(folder, file_name, ext=DEFAULT_EXT, silent=False):
    logger = logging.getLogger('check_icon_path')
    logger.setLevel(logging.INFO)
    icon_path = os.path.join(
        get_root_path(), folder, '.'.join([file_name, ext]))
    logger.debug('icon_path: {}'.format(icon_path))
    if all([not os.path.isfile(icon_path), not silent]):
        logger.warning('Icon does not exist at path:'.format(icon_path))
        logger.warning('{}{}'.format(SPACE, icon_path))
    return icon_path


def get_maya_icon(icon_name, silent=False):
    return check_icon_path(
        'maya', MAYA_ICONS.get(icon_name, ''), silent=silent)


def get_shape_icon(icon_name, silent=False):
    return check_icon_path('icon_name', icon_name, silent=silent)


def get_generic_icon(icon_name, silent=False):
    return check_icon_path('generic', icon_name, ext='svg', silent=silent)


def get_icon_path(icon_name):
    generic_icon = get_generic_icon(icon_name, silent=True)
    shape_icon = get_shape_icon(icon_name, silent=True)
    maya_icon = get_maya_icon(icon_name, silent=True)
    if all([not generic_icon, not shape_icon, not maya_icon]):
        raise RuntimeError(
            "No icon file could be found for icon_name '{}'".format(icon_name))
    if generic_icon:
        return generic_icon
    if shape_icon:
        return shape_icon
    if maya_icon:
        return maya_icon
