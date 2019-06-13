import getpass
import os
import logging
from supa.tools.lib.py_tools.maya import attributes, create_items, scene
from . import lib

reload(attributes)
reload(create_items)
reload(scene)
reload(lib)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)



# Users
def _init_logger(function_name):
    logger = logging.getLogger('{}.{}'.format(__name__, function_name))
    logger.setLevel(logging.INFO)
    return logger


def get_current_user():
    '''
    Gets and returns the current user using getpass.getuser()
    '''
    logger = _init_logger('get_current_user')
    current_user = getpass.getuser()
    if current_user:
        logger.debug("current_user: '{}'".format(current_user))
    else:
        logger.warning(
            "Can't get any current user name from getpass.getuser().")
    return current_user


def get_current_project():
    '''
    Gets and returns the currrent project from file name
    '''
    logger = _init_logger('get_current_project')

    logger.debug('Getting current project...')
    current_project = get_project_from_scene()
    if current_project:
        logger.debug("current_project: '{}'".format(current_project))
    else:
        logger.warning(
            "Unable to find current_project from file name. !!")
    return current_project


def check_file(file_path):
    return os.path.isfile(file_path)


# Scene Info
def get_scene_info(queried_part):
    '''
    Query scene name infos (project or root_name)
    '''
    logger = _init_logger('get_scene_info')
    logger.setLevel(logging.INFO)

    logger.debug('Queried part: {}'.format(queried_part))
    queriable_parts = (
        'root', 'project', 'scene_type', 'file_path', 'file_name', 'asset',
        'version')
    logger.debug('queriable_parts: {}'.format(queriable_parts))
    if queried_part not in queriable_parts:
        raise NameError(
            "queried_part '{}' is not queriable.".format(queried_part))
    # -------------------------------------------------------------------------

    # Get scene_full_path -----------------------------------------------------
    scene_full_path = scene.get_scene_full_path()
    if not scene_full_path:
        logger.warning("Current scene is untitled.")
        return ''
    logger.debug('scene_full_path: {}'.format(scene_full_path))
    # -------------------------------------------------------------------------

    scene_parts = scene_full_path.split('/')
    logger.debug('scene_parts: {}'.format(scene_parts))

    file_path = '/'.join(scene_parts[:-1])
    logger.debug('file_path: {}'.format(file_path))

    # Check Root Name ---------------------------------------------------------
    expected_root_names = ['PROJECTS', 'KABARET_PROJECTS']
    if not scene_parts:
        return ''
    if scene_parts[1] not in expected_root_names:
        raise NameError(
            "scene_parts[1] {} is not in expected_root_names {}"
            .format(scene_parts[1], expected_root_names))
    # -------------------------------------------------------------------------
    project = scene_parts[2]

    scene_type = scene_parts[-2]
    logger.debug("scene_type: '{}'".format(scene_type))

    file_name = scene_parts[-1]

    # Get Core file name ------------------------------------------------------
    core_file_name = file_name.split('.')[0]
    logger.debug("core_file_name: '{}'".format(core_file_name))
    # -------------------------------------------------------------------------

    # Get Version -------------------------------------------------------------
    version = ''
    version_parts = core_file_name.split('=')
    logger.debug('version_parts: {}'.format(version_parts))
    # -------------------------------------------------------------------------

    if version_parts:
        no_version_core_name = version_parts[-1]

        logger.debug('no_version_core_name: {}'.format(no_version_core_name))
        if len(version_parts) > 1:
            version = version_parts[0]

    logger.debug("version: '{}'".format(version))
    # -------------------------------------------------------------------------

    core_fn_parts = no_version_core_name.split('_')
    asset = ''

    logger.debug('core_fn_parts[-1]: {}'.format(core_fn_parts[-1]))
    logger.debug('core_fn_parts[-2]: {}'.format(core_fn_parts[-2]))

    if core_fn_parts[-1] == 'anim' and core_fn_parts[-2] == 'for':
        del core_fn_parts[-1]
        del core_fn_parts[-1]
    elif core_fn_parts[-1] in ('mod', 'setup', 'facial'):
        del core_fn_parts[-1]

    asset = '_'.join(core_fn_parts)

    logger.debug('asset: {}'.format(asset))

    root_project_path = os.path.join(
        scene_parts[0], os.path.sep, scene_parts[1])
    if queried_part == 'root':
        return root_project_path
    elif queried_part == 'project':
        return project
    elif queried_part == 'scene_type':
        return scene_type
    elif queried_part == 'asset':
        return asset
    elif queried_part == 'file_path':
        return file_path
    elif queried_part == 'file_name':
        return file_name


def get_project_from_scene():
    '''
    example: P:/KABARET_PROJECTS
    '''
    logger = _init_logger('get_project_from_scene')
    logger.debug('get_project_from_scene()...')

    project = get_scene_info('project')
    return project


def asset_smart_split(item=None):
    '''
    Reads an item name to guess the namespace pattern
    Return asset_name, asset_id and core_name
    # examples:
    # - 'name_id' (TFOU)
    # - 'name:id' (?)
    # - 'chars:name:id:for_anim' (MINUS)
    # - CHR_ENM_name_rig_id (RKB)
    # - CHR_HER_name_rig_id (RKB)
    # - CHR_HER_ANG_name_rig_id (RKB)
    '''

    if not item:
        raise NameError("No item given")

    logger = _init_logger('asset_smart_split')
    logger.setLevel(logging.INFO)

    logger.debug('Start()...')

    name_parts = item.split(':')
    name_parts_amount = len(name_parts)

    name_info = {
        'core_name': name_parts[-1],
        'asset_name': None,
        'asset_id': None
    }

    logger.debug('Looking for namespace_pattern...')
    # Pattern 1 ( RKB ) or 2 ( TFOU ) ...
    if name_parts_amount > 1 and name_parts_amount < 4:

        # Define namespace
        if name_parts_amount == 2:
            namespace, core_name = name_parts
        elif name_parts_amount == 3:
            namespace, facial, core_name = name_parts
        logger.debug('namespace: {}'.format(namespace))

        # Split namespace
        namespace_parts = namespace.split('_')
        namespace_parts_amount = len(namespace_parts)

        # Pattern 1 ( RKB ) a or b...
        if namespace_parts[0] == 'CHR' and \
                namespace_parts[1] in ('HER', 'ENM'):
            logger.debug('Pattern 1 ( RKB )')

            # Pattern 1.a  [ CHR_ENM_name_rig_id ]
            if namespace_parts_amount == 5 and namespace_parts[3] == 'rig':
                logger.debug('Pattern 1.a')

                name_info['asset_name'] = namespace_parts[2]
                name_info['asset_id'] = namespace_parts[4]

            # Pattern 1.b  [ CHR_HER_ANG_name_rig_id ]
            elif \
                    namespace_parts_amount == 6 and\
                    namespace_parts[2] == 'ANG' and\
                    namespace_parts[4] == 'rig':
                logger.debug('Pattern 1.b')

                name_info['asset_name'] = namespace_parts[4]
                name_info['asset_id'] = namespace_parts[5]

        # Pattern 2 (TFOU)  [ name_id ]
        elif name_parts_amount > 1 and name_parts_amount < 4 and\
                '_id' in name_parts[0]:
            logger.debug("Pattern 2: ('Asset Name'_id#)")

            if 'id' in namespace_parts[-1]:
                name_info['asset_name'] = '_'.join(namespace_parts[:-1])
                name_info['asset_id'] = namespace_parts[-1].replace('id', '')

    # Pattern 3  ( MINUS )  [ chars:name:id:for_anim ]
    elif \
            name_parts_amount == 5 and\
            name_parts[0] in ('CHARS', 'CAMS') and\
            'id' in name_parts[2] and\
            name_parts[3] == 'ForAnim':
        logger.debug('Pattern 3  ( MINUS )')

        name_info['asset_name'] = name_parts[1]
        name_info['asset_id'] = name_parts[2]

    # Default
    else:
        logger.debug('Failed to identify namespace_pattern.')
        scene.mPrint(
            'Unable to identify any namespace_pattern from selection')

    if not name_info:
        raise RuntimeError('name_info corrupted: {}'.format(name_info))

    logger.debug('name_info: {}'.format(name_info))
    return name_info


def get_selected_assets(get_ids=False):
    '''
    Returns the asset_name of selected objects
    # (if asset_smart_split can identify it).
    '''
    logger = _init_logger('get_selected_assets')
    logger.setLevel(logging.INFO)

    selected_items = scene.get_selection(long_name=False)

    asset_names = []
    asset_ids = []

    for item in selected_items:
        name_parts = asset_smart_split(item=item)
        logger.debug('name_parts: {}'.format(name_parts))

        asset_name = name_parts.get('asset_name', None)
        asset_id = name_parts.get('asset_id', None)
        core_name = name_parts.get('core_name', None)

        if not asset_name or not asset_id or not core_name:
                logger.debug('asset_name: {}'.format(asset_name))
                logger.debug('asset_id: {}'.format(asset_id))
                logger.debug('core_name: {}'.format(core_name))

                scene.mPrint("Unable to get asset name from {}.".format(item))
        else:
            if asset_name not in asset_names:
                asset_names.append(asset_name)
                asset_ids.append(asset_id)

    if get_ids:
        return asset_ids
    else:
        return asset_names


def add_to_BKSN(items, name_pattern='msh_grp'):
    '''
    Adds given items to the '#asset#_BKSN' selection set
    Note: This function creates the BKSN set first if it does not already exist
    '''

    logger = logging.getLogger(':')
    logger.setLevel(logging.INFO)

    # get asset
    asset = get_scene_info('asset')
    logger.info('asset: {}'.format(asset))

    bksn_name = '_'.join((asset, 'BKSN'))
    logger.info('bksn_name: {}'.format(bksn_name))

    bksn = create_items.create_pattern_set(
        name_pattern=name_pattern, set_name=bksn_name, fill_existing=True)
    logger.info('bksn: {}'.format(bksn))


def get_skin_file_path(item, current_user='simonreynaud'):
    root = get_scene_info('root')
    project = get_scene_info('project')
    asset = get_scene_info('asset')

    skin_file_path = os.path.join(
        root, project, 'AWAY', 'Users', current_user, asset, 'skin_export',
        '{}_skin_export.ma'.format(item))

    return skin_file_path


def get_default_file_path(scene_type, valid=True, version='VALID', item=None):
    logger = logging.getLogger('get_default_file_path')
    logger.setLevel(logging.INFO)

    # get current scene path --------------------------------------------------
    current_file_path = get_scene_info('file_path')
    logger.debug('current_file_path: {}'.format(current_file_path))
    # -------------------------------------------------------------------------

    # get current_scene_type --------------------------------------------------
    current_scene_type = get_scene_info('scene_type')
    logger.debug('current_scene_type: {}'.format(current_scene_type))
    # -------------------------------------------------------------------------

    # get current_file_name ---------------------------------------------------
    current_file_name = get_scene_info('file_name')
    logger.debug('current_file_name: {}'.format(current_file_name))
    # -------------------------------------------------------------------------

    if current_scene_type == scene_type:
        return current_file_path
    elif scene_type == 'skin':
        skin_file_path = get_skin_file_path(item)
        return skin_file_path

    # get file_path -----------------------------------------------------------
    file_path = current_file_path.replace(current_scene_type, scene_type)
    logger.debug('file_path: {}'.format(file_path))
    # -------------------------------------------------------------------------

    # get file_name -----------------------------------------------------------
    file_name = current_file_name.replace(current_scene_type, scene_type)
    if version:
        valid_prefix = '{}='.format(version)
    if valid_prefix not in file_name:
        file_name = '{}{}'.format(valid_prefix, file_name)
    logger.debug('file_name: {}'.format(file_name))
    # -------------------------------------------------------------------------

    # Compute full_name -------------------------------------------------------
    # full_path = os.path.join(file_path, file_name)
    full_path = '/'.join([file_path, file_name])
    logger.debug('full_path: {}'.format(full_path))
    # -------------------------------------------------------------------------

    return full_path


def check_file_exists(file_path):
    return os.path.isfile(file_path)


def update_vray_attr(item, value):
    logger = logging.getLogger('update_vray_attr')
    logger.setLevel(logging.DEBUG)

    # Patch msh_grp
    msh_grp = 'msh_grp'
    attr = lib.VRAY_ATTR
    vray_user_attr = '{}.{}'.format(msh_grp, attr)

    # if not maya.cmds.objExists(vray_user_attr):
    #     vray_user_attr = attributes.add_attr(item, 'string', attr)
    # attributes.set_attr_value(vray_user_attr, '{}=sel'.format(value))

    # Update
    logger.debug("Updating vray_user_attr: '{}'...".format(vray_user_attr))
    attributes.update_attr(vray_user_attr, '{}=sel'.format(value))
    return vray_user_attr


def update_vray_attr_from_asset():
    asset = get_scene_info('asset').split('=')[-1]
    # Patch msh_grp
    msh_grp = 'msh_grp'
    update_vray_attr(msh_grp, asset)
