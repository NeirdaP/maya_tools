import os
import logging
from supa.tools.lib.py_tools.supa_anim_bank import model
from supa.tools.lib.py_tools import supa_json
from supa.tools.lib.py_tools.supa_anim_bank import path

# reload(model)
# reload(supa_json)
# reload(path)


def _init_logger(function_name):
    logger = logging.getLogger('{}.{}'.format(__name__, function_name))
    logger.setLevel(logging.INFO)
    return logger


# Get data
def get_registered_admins():
    logger = _init_logger('get_registered_admins')
    logger.debug('Start...')
    logger.debug('reading registered_admins json...')

    reg_admins_file = path.get_registered_admins_file_path()
    registered_admins = supa_json.get_key_value_fom_file(
        reg_admins_file, 'admins', warning=False)

    for super_admin in ['simonreynaud', 'lan12']:
        if super_admin not in registered_admins:
            logger.info(
                "super_admin '{}' is not yet declared among the "
                "registered_admins. Adding it...".format(super_admin))
            registered_admins.append(super_admin)

    logger.debug("registered_admins: {}".format(registered_admins))

    return registered_admins


def get_registered_info(project):
    logger = _init_logger('get_registered_info')

    logger.debug('project: {}'.format(project))

    if not project:
        logger.debug('No project given. Returning None.')
        return None

    logger.debug("Getting project's saved data files...")
    saved_data_files = get_saved_data_files(project=project)

    for saved_data_file in saved_data_files:
        logger.debug('saved_data_file: {}'.format(saved_data_file))

    registered_assets = []
    registered_users = []
    registered_user_inputs = []
    separator = model.Model.SETTINGS.get('filename_sep')

    for saved_data_file in saved_data_files:
        root, ext = os.path.splitext(saved_data_file)
        if not root == 'Thumbs' and ext == '.json':
            name_parts = root.split(separator)
            sab_parts = name_parts[:2]
            logger.debug('sab_parts: {}'.format(sab_parts))

            asset, user = sab_parts

            user_input_parts = name_parts[3:]
            logger.debug('user_input_parts: {}'.format(user_input_parts))

            user_input = '_'.join(user_input_parts)

            if asset not in registered_assets:
                logger.debug(
                    "Adding asset '{}' to registered_assets...".format(asset))

                registered_assets.append(asset)

            if user not in registered_users:
                logger.debug(
                    "Adding user '{}' to registered_users...".format(user))
                registered_users.append(user)

            registered_user_inputs.append(user_input)
        logger.debug('')

    registered_informations = {}
    if registered_assets:
        registered_informations['assets'] = registered_assets
    if registered_users:
        registered_informations['users'] = registered_users
    if registered_user_inputs:
        registered_informations['user_inputs'] = registered_user_inputs

    logger.debug('registered_informations({})'.format(registered_informations))

    return registered_informations


def get_registered_assets(project):
    registered_info = get_registered_info(project=project)

    registered_assets = []

    if registered_info:
        registered_assets = registered_info.get('assets', [])

    return registered_assets


def get_registered_users(project):
    logger = _init_logger('get_registered_users')
    logger.debug('get_registered_users()...')

    registered_info = get_registered_info(project=project)
    logger.debug('registered_info: {}...'.format(registered_info))

    registered_users = []

    if registered_info:
        registered_users = registered_info.get('users', [])
        logger.debug('registered_users: {}'.format(registered_users))

    return registered_users


def get_registered_user_inputs(project):
    registered_info = get_registered_info(project=project)

    registered_user_inputs = []

    if registered_info:
        registered_user_inputs = registered_info.get('user_inputs', [])

    return registered_user_inputs


def get_locked_data(project):
    logger = _init_logger('get_locked_data')
    locked_data = []
    if project:
        logger.debug('reading locked_data json...')
        locked_data_file_path = path.get_locked_data_file_path(
            project=project)

        if os.path.isfile(locked_data_file_path):
            locked_data = supa_json.get_key_value_fom_file(
                locked_data_file_path, 'locked_files', warning=False)
        else:
            logger.debug(
                "No file could be found at '{}'."
                .format(locked_data_file_path))

    return locked_data


def get_public_data(project):
    logger = _init_logger('get_public_data')
    public_data = []
    if project:
        logger.debug('Getting public_data json file path...')
        public_data_file_path = path.get_public_data_file_path(project=project)

        if os.path.isfile(public_data_file_path):
            public_data = supa_json.get_key_value_fom_file(
                public_data_file_path, 'public_files', warning=False)
        else:
            logger.debug(
                "No file could be found at '{}'."
                .format(public_data_file_path))

    return public_data


def get_registered_projects():
    logger = _init_logger('get_registered_projects')
    projects_data_path = path.get_projects_data_path()

    logger.debug('projects_data_path: {}'.format(projects_data_path))
    registered_projects = []

    projects_data_path_content = os.listdir(projects_data_path)
    logger.debug(
        'projects_data_path_content: {}'
        .format(projects_data_path_content))

    for item in projects_data_path_content:
        logger.debug('item: {}'.format(item))
        full_item_path = os.path.join(projects_data_path, item)
        logger.debug('full_item_path: {}'.format(full_item_path))
        if os.path.isdir(full_item_path):
            registered_projects.append(item)

    logger.debug('registered_projects: {}'.format(registered_projects))
    return registered_projects


def get_saved_data_files(project=None):
    '''
    returns a sorted list containing saved data file names
    '''
    logger = _init_logger('get_saved_data_files')

    project_anim_data_path = path.get_project_anim_data_path(
        project=project)

    if not project:
        raise RuntimeError(
            "A project is needed. Provided project: '{}'.".format(project))

    anim_data = {}
    if not os.path.isdir(project_anim_data_path):
        print(
            'project_anim_data_path {} does not exist'
            .format(project_anim_data_path))
        return anim_data

    saved_data_files = os.listdir(project_anim_data_path)
    saved_data_files.sort()
    logger.debug('saved_data_files: {}'.format(
        saved_data_files))

    return saved_data_files


def filter_data_files(
        data_files=None,
        queried_asset_name=None,
        queried_user=None,
        filter_by_user=True,
        filter_by_asset=True):
    logger = _init_logger('filter_data_files')

    if not data_files:
        logger.error('no data_files given.')
        return []

    logger.debug('queried_asset_name: {}'.format(queried_asset_name))
    logger.debug('queried_user: {}'.format(queried_user))
    logger.debug('filter_by_user: {}'.format(filter_by_user))
    logger.debug('filter_by_asset: {}'.format(filter_by_asset))

    filtered_data_files = []
    for data_file in data_files:
        logger.debug('data_file: {}'.format(data_file))
        matching = 1

        if filter_by_asset and queried_asset_name not in data_file:
            logger.debug(
                "queried_asset_name '{}' not in data_file."
                .format(queried_asset_name))
            matching = 0

        if filter_by_user:
            if queried_user not in data_file:
                logger.debug(
                    "queried_user '{}' not in data_file."
                    .format(queried_user))
                matching = 0

        if matching:
            filtered_data_files.append(data_file)

    logger.debug('filtered_data_files: {}'.format(filtered_data_files))

    return filtered_data_files


def get_saved_data(
        project=None,
        queried_asset_name=None,
        queried_user=None,
        filter_by_user=True,
        filter_by_asset=True,
        progress_callback=None
):
    '''
    Returns a dictionnary containing every usefull informations about
    saved anim data (filtered)
    '''
    logger = _init_logger('get_saved_data')
    message_logger = logging.getLogger('SAB')
    message_logger.setLevel(logging.INFO)
    anim_data = {}
    if not project:
        logger.warning(
            "No project provided to get saved data from.")
        return anim_data

    logger.debug(
        "Getting project_anim_data_path fro project '{}'...".format(project))
    project_anim_data_path = path.get_project_anim_data_path(
        project=project)

    # Get Saved data files (and amount)
    saved_data_files = get_saved_data_files(project=project)
    saved_data_amount = 0
    if saved_data_files:
        saved_data_amount = len(saved_data_files)

    # Filter Saved data files
    filtered_saved_data_files = filter_data_files(
        data_files=saved_data_files,
        queried_asset_name=queried_asset_name,
        queried_user=queried_user,
        filter_by_user=filter_by_user,
        filter_by_asset=filter_by_asset)

    filtered_data_amount = 0
    if filtered_saved_data_files:
        filtered_data_amount = len(filtered_saved_data_files)

    message_logger.info(
        'Data filtered: Showing {}/{} saved data.'
        .format(filtered_data_amount, saved_data_amount))

    reading_progress = 0
    if progress_callback:
        progress_callback(
            progress=reading_progress,
            maximum=filtered_data_amount)

    exceptions = ('Thumbs.db')
    for saved_data_file in filtered_saved_data_files:
        logger.debug('')
        logger.debug('saved_data_file: {}'.format(saved_data_file))

        if saved_data_file in exceptions:
            logger.debug(
                "'{}' is an exception to be ignored. ".format(saved_data_file))
        else:
            base_name, extention = os.path.splitext(saved_data_file)
            logger.debug('base_name: {}'.format(base_name))
            logger.debug('extention: {}'.format(extention))

            saved_data_file_path = os.path.join(
                project_anim_data_path, saved_data_file)

            if extention == '.json':
                icon_path = saved_data_file_path.replace(extention, '.jpg')

                saved_data = supa_json.get_dict_from_file(
                    saved_data_file_path)

                asset_name = saved_data.get('asset_name', None)
                asset_id = saved_data.get('asset_id', None)
                author = saved_data.get('author', None)
                min_time = saved_data.get('min_time', None)
                max_time = saved_data.get('max_time', None)
                user_input = saved_data.get('user_input', None)
                items = saved_data.get('items', None)

                logger.debug('asset_name: {}'.format(asset_name))
                logger.debug('asset_id: {}'.format(asset_id))
                logger.debug('author: {}'.format(author))
                logger.debug('min_time: {}'.format(min_time))
                logger.debug('max_time: {}'.format(max_time))
                logger.debug('user_input: {}'.format(user_input))
                logger.debug('items: {}'.format(items))
                items_amount = len(items)
                logger.debug('items_amount: {}'.format(items_amount))

                anim_data_values = anim_data[user_input] \
                    if base_name in anim_data \
                    else {}
                logger.debug('anim_data_values: {}'.format(anim_data_values))

                anim_data_values['anim_file'] = saved_data_file_path
                anim_data_values['asset_name'] = asset_name
                anim_data_values['asset_id'] = asset_id
                anim_data_values['author'] = author
                anim_data_values['min_time'] = min_time
                anim_data_values['max_time'] = max_time
                anim_data_values['user_input'] = user_input
                anim_data_values['items_amount'] = items_amount
                if os.path.isfile(icon_path):
                    anim_data_values['icon'] = icon_path

                anim_data[saved_data_file_path] = anim_data_values
            else:
                logger.debug("Ignoring file '{}'".format(saved_data_file))

        reading_progress += 1
        if progress_callback:
            progress_callback(
                progress=reading_progress)

    logger.debug('')
    logger.debug('anim_data: {}'.format(anim_data))

    return anim_data


# Filter saved_data
def filter_saved_data(
        current_user=None,
        project=None,
        anim_data=None,
        queried_asset_name=None,
        queried_user=None,
        filter_by_user=True,
        filter_by_asset=True,
        progress_callback=None):
    logger = _init_logger('filter_saved_data')

    if not current_user:
        logger.info(
            "No current_user provided.")
        return {}

    if not project:
        logger.info(
            "No project provided.")
        return {}

    if not anim_data:
        logger.info(
            "No anim_data to filter.")
        return {}

    if progress_callback:
        progress_callback(
            progress=0,
            maximum=len(anim_data))

    filtered_anim_data = {}
    for key, item in anim_data.iteritems():
        logger.debug('key: {}'.format(key))

        anim_datum = item
        author = anim_datum['author']
        asset_name = anim_datum['asset_name']

        logger.debug('anim_datum: {}'.format(anim_datum))
        logger.debug('author: {}'.format(author))
        logger.debug('asset_name: {}'.format(asset_name))

        remove = 0
        reason = ''
        # private = True
        # public_data = get_public_data(project)
        # if anim_datum in public_data:
        #     private = False

        # if private and author != current_user:
        #     remove = 1
        #     reason += (
        #         "| data is set to private and does not belong to current_user "
        #         "'{}'".format(current_user))

        if filter_by_user and author != queried_user:
            remove = 1
            reason += (
                "| author '{}' is different from queried_user '{}'."
                .format(author, queried_user))

        if filter_by_asset and asset_name != queried_asset_name:
            remove = 1
            reason += (
                "| asset_name '{}' is different from queried_asset_name '{}'"
                .format(asset_name, queried_asset_name))

        if remove:
            logger.debug("Ignoring item {}...".format(key))
            logger.debug('reason: {}'.format(reason))
            logger.debug('anim_data[key]: {}'.format(anim_data[key]))
        else:
            logger.debug('Adding anim_datum to filtered_anim_data dict...')
            filtered_anim_data[key] = anim_datum

    return filtered_anim_data


# Set data
def set_registered_admins():
    print 'set_registered_admins'


def get_valid_spaces():
    return ['public', 'private']


def get_time_export_modes():
    return [
        'Current Frame',
        'Selected Range',
        'Scene Range',
        'Global Scene Range',
        'Custom Range'
    ]


def lock_data(data_file=None, project=None):
    logger = _init_logger('lock_data')
    if not data_file:
        print "Please specify a data_file."
    if not project:
        print "Please specify a project."
    logger.debug('data_file: {}'.format(data_file))
    logger.debug('project: {}'.format(project))

    locked_data_file_path = path.get_locked_data_file_path(project)
    locked_data_files = get_locked_data(project)
    if locked_data_files:
        if data_file in locked_data_files:
            print 'data_file {} is already locked.'.format(data_file)
            return False
    else:
        locked_data_files = []
    locked_data_files.append(data_file)

    locked_data = {'locked_files': locked_data_files}
    if supa_json.write_file(locked_data, locked_data_file_path):
        return True
    else:
        return False


def unlock_data(data_file=None, project=None):
    logger = _init_logger('unlock_data')

    if not data_file:
        print "Please specify a data_file."
    if not project:
        print "Please specify a project."
    logger.debug('data_file: {}'.format(data_file))
    logger.debug('project: {}'.format(project))

    locked_data_file_path = path.get_locked_data_file_path(project)
    locked_data_files = get_locked_data(project)
    if not locked_data_files:
        print 'data_file {} is not locked.'.format(data_file)
        return False

    if data_file not in locked_data_files:
        print 'data_file {} is not locked.'.format(data_file)
        return False

    locked_data_files.remove(data_file)

    locked_data = {'locked_files': locked_data_files}
    if supa_json.write_file(locked_data, locked_data_file_path):
        return True
    else:
        return False


def publish_data(data_file=None, project=None):
    logger = _init_logger('publish_data')

    if not data_file:
        print "Please specify a data_file."
    if not project:
        print "Please specify a project."
    logger.debug('data_file: {}'.format(data_file))
    logger.debug('project: {}'.format(project))

    public_data_file_path = path.get_public_data_file_path(project)
    public_data_files = get_public_data(project)
    if public_data_files:
        if data_file in public_data_files:
            logger.info("data_file '{}' is already public.".format(data_file))
            return False
    else:
        public_data_files = []
    public_data_files.append(data_file)

    public_data = {'public_files': public_data_files}
    if supa_json.write_file(public_data, public_data_file_path):
        return True
    else:
        return False


def unpublish_data(data_file=None, project=None):
    logger = _init_logger('unpublish_data')

    if not data_file:
        print "Please specify a data_file."
    if not project:
        print "Please specify a project."
    logger.debug('data_file: {}'.format(data_file))
    logger.debug('project: {}'.format(project))

    public_data_file_path = path.get_public_data_file_path(project)
    public_data_files = get_public_data(project)
    if not public_data_files:
        logger.info("data_file '{}' is already private.".format(data_file))
        return False

    if data_file not in public_data_files:
        logger.info("data_file '{}' is already private.".format(data_file))
        return False

    public_data_files.remove(data_file)

    public_data = {'public_files': public_data_files}
    if supa_json.write_file(public_data, public_data_file_path):
        return True
    else:
        return False


# Build file path
def compute_destination_file_path(
        project, asset, user, user_input,
        extention):

    logger = _init_logger(
        '{}.compute_destination_file_path')
    if not project:
        raise RuntimeError("project can't be empty.")
        return False
    if not asset:
        raise RuntimeError("asset can't be empty.")
        return False
    if not user:
        raise RuntimeError("user can't be empty.")
        return False
    if not user_input:
        raise RuntimeError("user_input can't be empty.")
        return False
    if not extention:
        raise RuntimeError("extention can't be empty.")
        return False

    if project not in get_registered_projects():
        raise RuntimeError(
            "project '{}' is not registered.".format(project))

    if asset not in get_registered_assets(project):
        logger.info("asset '{}' is not registered yet.".format(asset))

    if user not in get_registered_users(project):
        logger.info("user '{}' is not yet registered.".format(user))

    if extention not in ('.json', '.jpg'):
        raise RuntimeError(
            "extention '{}' is not valid.".format(extention))

    project_anim_data_path = path.get_project_anim_data_path(project)

    if not os.path.isdir(project_anim_data_path):
        if not project:
            raise RuntimeError(
                "project_anim_data_path '{}' doesn't exist."
                .format(project_anim_data_path))
    logger.debug('project_anim_data_path: {}'.format(project_anim_data_path))
    separator = model.Model.SETTINGS.get('filename_sep')
    file_name = separator.join([asset, user, user_input])
    file_name += extention
    logger.debug('file_name: {}'.format(file_name))

    destination_file_path = os.path.join(project_anim_data_path, file_name)
    logger.debug('destination_file_path: {}'.format(destination_file_path))

    return destination_file_path
