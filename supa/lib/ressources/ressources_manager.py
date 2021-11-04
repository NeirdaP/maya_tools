import os
from smks_core.utils.python import logging_tools

RASTER_EXTS = ('png', 'bmp', 'tif', 'gif', 'jpg')
VECTOR_EXTS = ('svg', 'eps', 'pdf', 'ai', 'dxf')
DEFAULT_EXT = RASTER_EXTS[0]

MAYA_ICONS = {
    'objectSet': 'out_objectSet',
    'nurbsCurve': 'out_nurbsCurve',
    'nurbsSurface': 'out_nurbsSurface',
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
    'camera': 'out_camera',
    'ik_spline': 'out_ikSplineSolver',
    'connection': 'input',
    'hierarchy': 'parent',
    'pointConstraint': 'out_pointConstraint',
    'orientConstraint': 'orientConstraint',
    'parentConstraint': 'parentConstraint',
    'point and orient': 'rotate_M',
}
SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def get_root_path():
    current_file_path = os.path.abspath(__file__)
    LOGGER.debug('current_file_path: {}'.format(current_file_path))

    # Get upper directory path twice
    parent_dir_path = os.path.abspath(
        os.path.join(current_file_path, os.pardir))
    LOGGER.debug('parent_dir_path: {}'.format(parent_dir_path))

    icons_path = os.path.join(parent_dir_path, 'icons')
    LOGGER.debug('icons_path: {}'.format(icons_path))
    return icons_path


def check_icon_path(folder, file_name, ext=DEFAULT_EXT, silent=False):
    LOGGER.debug('file_name: {}'.format(file_name))
    LOGGER.debug('ext: {}'.format(ext))
    icon_path = os.path.join(
        get_root_path(), folder, '.'.join([file_name, ext]))
    LOGGER.debug('icon_path: {}'.format(icon_path))
    if not os.path.isfile(icon_path):
        if not silent:
            LOGGER.warning('Icon does not exist at path:')
            LOGGER.warning("{}'{}'".format(SPACE, icon_path))
        return None

    LOGGER.debug('Icon exists at path:')
    LOGGER.debug("{} '{}'".format(SPACE, icon_path))
    return icon_path


def get_maya_icon(icon_name, silent=False):
    name_match = MAYA_ICONS.get(icon_name, '')
    if not name_match:
        if not silent:
            LOGGER.warning(
                "No match for '{}' in MAYA_ICONS dict.".format(icon_name))
        return None
    return check_icon_path('maya', name_match, silent=silent)


def get_shape_icon(icon_name, silent=False):
    return check_icon_path('shape', icon_name, ext='svg', silent=silent)


def get_generic_icon(icon_name, silent=False):
    return check_icon_path('generic', icon_name, ext='svg', silent=silent)


def get_icon_path(icon_name, raise_empty=False, silent=True):
    generic_icon = get_generic_icon(icon_name, silent=silent)
    shape_icon = get_shape_icon(icon_name, silent=silent)
    maya_icon = get_maya_icon(icon_name, silent=silent)
    if all([not generic_icon, not shape_icon, not maya_icon]):
        message = "No icon file could be found for icon_name '{}'".format(
            icon_name)
        if raise_empty:
            raise RuntimeError(message)
        else:
            if not silent:
                LOGGER.warning(message)
    if generic_icon:
        return generic_icon
    if shape_icon:
        return shape_icon
    if maya_icon:
        return maya_icon
