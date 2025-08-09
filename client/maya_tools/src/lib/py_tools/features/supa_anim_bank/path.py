import os
from smks_core.src.python import json_tools
from smks_core.src.logging.singletons import LOGGER


# reload(json_tools)


def _init_logger(function_name):
    logger = LOGGER.getLogger('{}.{}'.format(__name__, function_name))
    logger.setLevel(LOGGER.INFO)
    return logger


# Get path
def get_data_path():
    '''
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data
    '''
    data_path = os.path.join(
        'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', '_sab_data')
    return data_path


def get_config_path():
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/_config
    '''
    data_path = get_data_path()
    config_path = os.path.join(data_path, '_config')
    return config_path


def get_projects_data_path():
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/projects
    '''
    data_path = get_data_path()
    projects_data_path = os.path.join(data_path, 'projects')
    return projects_data_path


def get_project_data_path(project=None):
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/projects/IAM
    '''
    if not project:
        raise RuntimeError(
            "A project is needed. Provided project: '{}'.".format(project))

    data_path = get_projects_data_path()
    project_data_path = os.path.join(data_path, project)
    return project_data_path


def get_registered_users_file_path():
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/_config/registered_users.json
    '''
    config_path = get_config_path()
    registered_users_file_path = os.path.join(
        config_path, 'registered_users.json')
    return registered_users_file_path


def get_registered_admins_file_path():
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/_config/registered_admins.json
    '''
    config_path = get_config_path()
    registered_admins_file_path = os.path.join(
        config_path, 'registered_admins.json')
    return registered_admins_file_path


def get_registered_assets_file_path(project=None):
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/projects/IAM/registered_assets.json
    '''
    if not project:
        raise RuntimeError(
            "A project is needed. Provided project: '{}'.".format(project))

    project_data_path = get_project_data_path(project=project)
    registered_assets_file_name = 'registered_assets.json'
    registered_assets_file_path = os.path.join(
        project_data_path, registered_assets_file_name)
    return registered_assets_file_path


def get_locked_data_file_path(project=None):
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/projects/IAM/locked_data.json
    '''
    if not project:
        raise RuntimeError(
            "A project is needed. Provided project: '{}'.".format(project))

    project_data_path = get_project_data_path(project=project)
    locked_data_file_name = 'locked_data.json'
    locked_data_file_path = os.path.join(
        project_data_path, locked_data_file_name)
    return locked_data_file_path


def get_public_data_file_path(project):
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/projects/IAM/public_data.json
    '''
    logger = _init_logger('data.get_public_data_file_path')
    if not project:
        logger.warning(
            "A project is needed. Provided project: '{}'.".format(project))
        raise RuntimeError(
            "A project is needed. Provided project: '{}'.".format(project))

    project_data_path = get_project_data_path(project=project)
    public_data_file_name = 'public_data.json'
    public_data_file_path = os.path.join(
        project_data_path, public_data_file_name)
    return public_data_file_path


def get_project_anim_data_path(project=None):
    '''
    example: L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/projects/IAM/anim_data
    '''
    logger = _init_logger('data.get_project_anim_data_path')
    if not project:
        raise RuntimeError(
            "A project is needed. Provided project: '{}'.".format(project))

    project_data_path = get_project_data_path(project=project)
    project_anim_data_path = os.path.join(project_data_path, 'anim_data')
    logger.debug('project_anim_data_path %s', project_anim_data_path)
    return project_anim_data_path


def get_data_config_path():
    '''
    example: L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/_config
    '''
    data_path = get_data_path()
    data_config_path = os.path.join(data_path, '_config')
    return data_config_path


def get_default_icon_path():
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/_config/anim_datum_default.png
    '''
    config_path = get_data_config_path()
    icon_file_name = 'anim_datum_default.png'
    default_icon_path = os.path.join(config_path, icon_file_name)
    return default_icon_path


def get_locked_texture_path():
    '''
    example:
    L:/SCRIPTBANK/Maya/SetupLIB/_sab_data/_config/locked_texture.png
    '''
    config_path = get_data_config_path()
    texture_file_name = 'locked_texture.png'
    locked_texture_path = os.path.join(config_path, texture_file_name)
    return locked_texture_path


# Check File/Directory
def check_directory(path):
    '''
    Returns True if a path exists or False otherwise
    '''
    if os.path.isdir(path):
        return True
    else:
        return False


def check_registered_assets_file(project):
    registered_assets_file_path = \
        get_registered_assets_file_path(project)
    if not os.path.isfile(registered_assets_file_path):
        return False
    else:
        return True


def check_registered_users_file():
    '''
    '''
    registered_users_file_path = \
        get_registered_users_file_path()

    if not os.path.isfile(registered_users_file_path):
        return False
    else:
        return True


def check_registered_admins_file():
    '''
    '''
    registered_admins_file_path = \
        get_registered_admins_file_path()

    if not os.path.isfile(registered_admins_file_path):
        return False
    else:
        return True


def check_locked_data_file(project):
    '''
    '''
    locked_data_file_path = \
        get_locked_data_file_path(project)

    if not os.path.isfile(locked_data_file_path):
        return False
    else:
        return True


def check_public_data_file(project):
    '''
    '''
    public_data_file_path = \
        get_public_data_file_path(project)

    if not os.path.isfile(public_data_file_path):
        return False
    else:
        return True


# Create File/Directory
def create_directory(path):
    '''
    Create a directory at given path
    '''
    logger = _init_logger('create_directory')

    if not os.path.isdir(path):
        logger.debug(
            "Directory '{}' does not exist yet. Creating it...".format(path))

        os.makedirs(path)

        if os.path.isdir(path):
            logger.debug(
                "Directory '{}' successfully created. ".format(path))

            return True
        else:
            logger.debug(
                "Error during Directory '{}' creation. ".format(path))
    else:
        return


def create_registered_assets_file(project):
    registered_assets_file_path = \
        get_registered_assets_file_path(project)

    if not os.path.isfile(registered_assets_file_path):
        json_tools.write_json_file({}, registered_assets_file_path)
        return True
    else:
        return False


def create_registered_admins_file():
    registered_admins_file_path = \
        get_registered_admins_file_path()

    if not os.path.isfile(registered_admins_file_path):
        json_tools.write_json_file({}, registered_admins_file_path)
        return True
    else:
        return False


def create_registered_users_file():
    registered_users_file_path = \
        get_registered_users_file_path()

    if not os.path.isfile(registered_users_file_path):
        json_tools.write_json_file({}, registered_users_file_path)
        return True
    else:
        return False


def create_locked_data_file(project):
    locked_data_file_path = \
        get_locked_data_file_path(project)

    if not os.path.isfile(locked_data_file_path):
        json_tools.write_json_file({}, locked_data_file_path)
        return True
    else:
        return False


def create_public_data_file(project):
    public_data_file_path = \
        get_public_data_file_path(project)

    if not os.path.isfile(public_data_file_path):
        json_tools.write_json_file({}, public_data_file_path)
        return True
    else:
        return False
