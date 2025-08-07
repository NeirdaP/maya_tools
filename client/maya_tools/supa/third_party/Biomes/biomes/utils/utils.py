import os

from qtpy import QtGui
from .. import icons
from .. import plugins
import fnmatch

REPLACE_IF_EXISTS = 1
UPDATE_IF_EXISTS = 2
RENAME_IF_EXISTS = 3
SKIP_IF_EXISTS = 4


def get_icon(name):
    icon_path = get_icon_path(name)

    return QtGui.QIcon(icon_path)


def get_icon_path(name):
    icons_folder_path = os.path.dirname(icons.__file__)
    return os.path.join(icons_folder_path, name).replace("\\", "/")


def get_icons_folder_path():
    return os.path.dirname(icons.__file__).replace("\\", "/")


def get_plugins_folder_path():
    return os.path.dirname(plugins.__file__).replace("\\", "/")


def get_user_folder(folder=""):
    try:
        user_path = os.environ["USERPROFILE"]
    except KeyError:
        user_path = os.path.expanduser('~')
    return os.path.join(user_path, folder)


def copy_file(
        source, destination, destination_name='',
        if_exists_behavior=REPLACE_IF_EXISTS,
        ensure_dir_exists=True, skip_pattern=None):
    """
    Copy a source file into a folder
    :param (str) source: Source path
    :param (str) destination: Destination folder/file path
    :param (str) destination_name: Optional destination file name (otherwise it
     will take the source file name)
    :param (int) if_exists_behavior: REPLACE_IF_EXISTS, UPDATE_IF_EXISTS,
    RENAME_IF_EXISTS : Behavior if the folder already exists
    :param logger: Function that permit to treat messages
    :param ensure_dir_exists: ensures all dirs from given path exists
    :param (str) skip_pattern: fnmatch pattern which will skip file copy
    :return: Destination file
    """
    import shutil
    import os

    if os.path.isdir(destination) or destination.endswith("/"):
        if not destination_name:
            destination_name = os.path.basename(source)
        destination_folder = destination
        destination = os.path.join(destination, destination_name)
    else:
        destination_folder = os.path.dirname(destination)

    do_it = False
    if os.path.exists(destination):
        if if_exists_behavior == REPLACE_IF_EXISTS:
            do_it = True
        elif if_exists_behavior == UPDATE_IF_EXISTS:
            if file_modification_date(source)\
                    - file_modification_date(destination) > 50:
                do_it = True
        elif if_exists_behavior == RENAME_IF_EXISTS:
            destination_name = "%d_" + destination_name
            i = 2
            while os.path.exists(
                    os.path.join(destination_folder, destination_name % i)):
                i = i + 1
            do_it = True
    else:
        do_it = True

    if do_it:
        if ensure_dir_exists:
            try:
                os.makedirs(destination_folder)
            except OSError:
                pass

        if not skip_pattern or not fnmatch.fnmatch(
                os.path.basename(source), skip_pattern):
            with open(destination, 'w'):
                pass
            shutil.copy2(source, destination)
    else:
        pass
    return destination


def file_modification_date(path):
    """
    http://stackoverflow.com/a/39501288/1709587
    return time in seconds
    """

    import os
    import platform

    if not os.path.exists(path):
        return 0
    if platform.system() == 'Windows':
        return os.path.getmtime(path)
    else:
        stat = os.stat(path)
        return stat.st_mtime
