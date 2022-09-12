import os

RASTER_EXTS = ('png', 'bmp', 'tif', 'tiff', 'gif', 'jpg', 'jpeg')
VECTOR_EXTS = ('svg', 'eps', 'pdf', 'ai', 'dxf')
EXTS = VECTOR_EXTS + RASTER_EXTS

# name match dict for maya icons with nice names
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
    """
    Add given folder to the registered icon folders list, if not already in.
    :param folder:
    :type folder:
    :return:
    :rtype:
    """
    global _ICON_FOLDERS
    if not os.path.isdir(folder):
        raise OSError("folder {} is not valid".format(folder))
    if folder not in _ICON_FOLDERS:
        _ICON_FOLDERS.append(folder)


def get_icon_path(folder, icon_name, extensions=EXTS):
    """
    Get an existing icon path from given folder, icon_name and list of
    possible extensions. If no icon can be found, return None.
    :param folder: root path containing icon files
    :type folder: str
    :param icon_name: name of the icon file (without extension)
    :type icon_name: str
    :param extensions: list of extension strings
    :type extensions: list
    :return: icon path if a file exists
    :rtype: str
    """
    for ext in extensions:
        final_icon_name = icon_name
        if folder.endswith('maya'):
            final_icon_name = MAYA_ICONS.get(icon_name)
            if not final_icon_name:
                final_icon_name = icon_name
        icon_path = os.path.join(folder, '.'.join([final_icon_name, ext]))
        if os.path.isfile(icon_path):
            return icon_path
    return None


def update_cache(icon_name):
    """
    Look for given icon name in every registered icon folder and updates the
    icons cache if an actual icon file is found.
    :param icon_name: icon name (without extension)
    :type icon_name:
    :return:
    :rtype:
    """
    global _ICON_FOLDERS
    global _ICONS_CACHE
    for folder in _ICON_FOLDERS:
        icon_path = get_icon_path(folder, icon_name)
        if icon_path:
            _ICONS_CACHE[icon_name] = icon_path
            break


def get_icon_path_from_name(icon_name):
    """
    Get an existing icon path from given icon name (without extension)
    :param icon_name: icon name (without extension)
    :type icon_name: str
    :return: existing icon file path
    :rtype: str
    """
    global _ICON_FOLDERS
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
