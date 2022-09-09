import os
from smks_core.logging import LOGGER, SPACE

RASTER_EXTS = ('png', 'bmp', 'tif', 'tiff', 'gif', 'jpg', 'jpeg')
VECTOR_EXTS = ('svg', 'eps', 'pdf', 'ai', 'dxf')
EXTS = VECTOR_EXTS + RASTER_EXTS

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

_ICON_FOLDERS = []
_ICONS_CACHE = {}


class ResourcesRegistrationError(Exception):
    def __init__(self, message):
        super(ResourcesRegistrationError, self).__init__(message)


class MissingResourceError(Exception):
    def __init__(self, message):
        super(MissingResourceError, self).__init__(message)


def register_icon_folder(folder):
    global _ICON_FOLDERS
    # print('_ICON_FOLDERS: {}'.format(_ICON_FOLDERS))
    # print('Registering folder {}...'.format(folder))
    if not os.path.isdir(folder):
        raise OSError("folder {} is not valid".format(folder))
    if folder not in _ICON_FOLDERS:
        _ICON_FOLDERS.append(folder)
    # print('_ICON_FOLDERS: {}'.format(_ICON_FOLDERS))


def get_icon_path(folder, icon_name, extensions=EXTS):
    """

    :param folder: root path containing icon files
    :type folder:
    :param icon_name: name of the icon file (without extention)
    :type icon_name:
    :param extensions: list of extension strings
    :type extensions:
    :return: icon path if a file exists
    :rtype: os.path
    """
    # print('Getting icon_path...')
    # print('icon_folder: {}'.format(folder))
    # print('icon_name: {}'.format(icon_name))

    for ext in extensions:
        # print('ext: {}'.format(ext))
        final_icon_name = icon_name
        if folder.endswith('maya'):
            final_icon_name = MAYA_ICONS.get(icon_name)
            if not final_icon_name:
                print('Unable to find specific maya icon: {}'.format(icon_name))
                final_icon_name = icon_name
        icon_path = os.path.join(folder, '.'.join([final_icon_name, ext]))
        # print('icon_path: {}'.format(icon_path))
        if os.path.isfile(icon_path):
            # print('Icon exists at path:')
            # print('{}{}'.format(SPACE, icon_path))
            return icon_path

    # print('Icon does not exist at path:')
    # print('{}{}'.format(SPACE, icon_path))
    return None


def update_cache(icon_name):
    # print('Updating icons_cache...')
    global _ICON_FOLDERS
    global _ICONS_CACHE
    # print('_ICON_FOLDERS: {}'.format(_ICON_FOLDERS))
    for folder in _ICON_FOLDERS:
        icon_path = get_icon_path(folder, icon_name)
        if icon_path:
            # print('{}Found an icon named {} in {} folder'.format(
            #     SPACE, icon_name, folder))
            _ICONS_CACHE[icon_name] = icon_path
            # print('{}Updated _ICONS_CACHE[{}]: {}'.format(
            #     SPACE, icon_name, _ICONS_CACHE.get(icon_name)))
            break


def get_icon_path_from_name(icon_name):
    global _ICON_FOLDERS

    # print('Getting icon_path from name {} ...'.format(icon_name))
    if not _ICON_FOLDERS:
        raise ResourcesRegistrationError('Please register icon folders first.')

    cached_icon = _ICONS_CACHE.get(icon_name)
    if not cached_icon:
        # Look for an existing icon to add to the _CACHE
        update_cache(icon_name)

    cached_icon = _ICONS_CACHE.get(icon_name)
    if cached_icon:
        return cached_icon
    raise MissingResourceError(
        'Unable to find icon_path from icon_name {}'.format(icon_name))
