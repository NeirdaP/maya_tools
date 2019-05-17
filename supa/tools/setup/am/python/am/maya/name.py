import logging
import maya.cmds
from supa_python.maya import scene

reload(scene)


# Default facial namespace
FACIAL_NS = 'facial'
MINUS_NS = ('CHARS', 'PROPS', 'CAM')
SPACE = ' ' * 4


def _init_logger(function_name):
    logger = logging.getLogger('.'.join([__name__, function_name]))
    logger.setLevel(logging.INFO)
    return logger


def get_base_name(item):
    '''
    returns a basename composed of item's 2 first name parts
    Can also be parsed and split by: print '12_'.isdigit() -> True
    '''
    base_name = '_'.join(item.split('_')[:2])
    return base_name


def resolve_name(name):
    logger = logging.getLogger('resolve_name')
    logger.setLevel(logging.DEBUG)
    short_name = name.split('|')[-1]
    if not maya.cmds.objExists(short_name):
        logger.debug(
            "short_name '{}' doesn't exist yet. No need to resolve it.".format(
                short_name))
        return short_name
    i = 1
    resolved_name = str(short_name)
    while maya.cmds.objExists(resolved_name):
        resolved_name = '{}{}'.format(short_name, i)
        i += 1
    logger.debug(
        "short_name '{}' already existed. Using resolved_name '{}' instead."
        .format(short_name, resolved_name))

    if not resolved_name:
        raise NameError('Unable to resolve name {}'.format(name))
    return resolved_name


# item name -------------------------------------------------------------------
def get_namespaces_from_items(items):
    logger = logging.getLogger('get_namespaces_from_items')
    logger.setLevel(logging.DEBUG)

    items_namespaces = []
    if items:
        logger.debug('items ({}):'.format(len(items)))
        for item in items:
            logger.debug('{} - {}'.format(SPACE, item))
            char_namespaces = get_namespaces_from_item(item)
            if char_namespaces:
                if char_namespaces not in items_namespaces:
                    items_namespaces.append(char_namespaces)
        logger.debug('items_namespaces: {}:'.format(items_namespaces))
    else:
        logger.error('No item provided to get namespaces from')
    return items_namespaces


def get_short_name_from_item(item=None):
    '''
    returns the short name of the object (may contain namespaces though)
    '''
    if not item:
        message = ('No item given to get short name from.')
        scene.mPrint(message)
        raise NameError(message)

    name_parts = item.split('|')
    if not name_parts:
        maya.mel.eval(
            'error("Unable to get any short name from selection.");')

    short_name = name_parts[-1]
    return short_name


def get_name_parts_from_item(item=None, part=None):
    '''
    returns a list of name parts or the core name of the object
    ( without namespace)
    '''
    if not item:
        message = ('No item given to get name parts from.')
        scene.mPrint(message)
        raise NameError(message)

    item_short_name = get_short_name_from_item(item)

    name_parts = item_short_name.split(':')
    if not name_parts:
        raise NameError()
    core_name = name_parts[-1]
    namespaces = name_parts[:-1]

    if part == 'core':
        return core_name
    elif part == 'namespace':
        return namespaces


def get_namespaces_from_item(item=None):
    '''
    returns a list of namespaces
    '''
    if not item:
        message = ('No item given to get namespace from.')
        scene.mPrint(message)
        raise NameError(message)

    namespaces = get_name_parts_from_item(item=item, part='namespace')

    if not namespaces:
        maya.mel.eval(
            'warning("Unable to get any namespace from selection.");')

    return namespaces


def get_core_name_from_item(item=None):
    '''
    returns the short name without any namespace
    '''
    if not item:
        message = ('No item given to get core name from.')
        scene.mPrint(message)
        raise NameError(message)

    core_name = get_name_parts_from_item(item=item, part='core')
    return core_name


def get_pattern_from_name_parts(namespaces=[], core_name=''):
    logger = logging.getLogger('Maya')
    logger.setLevel(logging.INFO)

    logger.debug('namespaces: {}'.format(namespaces))
    name_parts = list(namespaces)
    name_parts.append(core_name)
    logger.debug('name_parts: {}'.format(name_parts))

    if name_parts:
        return ':'.join(name_parts)
    else:
        return None


def get_replaced_items(items=[], search='', replace=''):
    if not items:
        scene.mPrint("items argument can not be empty!")

    for item in items:
        if not maya.cmds.objExists(item):
            scene.mPrint("Item: '{}' doesn't exist!".format(item))

    if search == '' and replace == '':
        scene.mPrint(
            "Both search and replace are empty!"
            " select_replaced_items() aborted.")

    replaced_items = []
    for item in items:
        new_item = item.replace(search, replace)
        replaced_items.append(new_item)
    return replaced_items


def get_best_item_candidate(
        saved_item_long=None,
        saved_asset_id=None,
        saved_asset_name=None,
        replace_asset=None,
        replace_id=None,
        use_short_name=True,
        ignore_namespace=False,
        on_selection_only=[]):

    logger = _init_logger('get_best_item_candidate')

    # Print input arguments
    logger.debug('saved_item_long: {}'.format(saved_item_long))
    logger.debug('saved_asset_id: {}'.format(saved_asset_id))
    logger.debug('saved_asset_name: {}'.format(saved_asset_name))
    logger.debug('replace_asset: {}'.format(replace_asset))
    logger.debug('replace_id: {}'.format(replace_id))
    logger.debug('use_short_name: {}'.format(use_short_name))
    logger.debug('ignore_namespace: {}'.format(ignore_namespace))

    item_candidate = None

    # Get short name by keeping only last name particle
    saved_item_short = get_short_name_from_item(
        item=saved_item_long)
    logger.debug('saved_item_short: {}'.format(saved_item_short))

    # use_short_name argument
    if use_short_name:
        item_candidate = saved_item_short
    else:
        item_candidate = saved_item_long

    # split item_name to get namespace
    saved_namespaces = get_namespaces_from_item(
        item=saved_item_short)
    namespace = None
    if saved_namespaces:
        namespaces_amount = len(saved_namespaces)
        if namespaces_amount < 2:
            namespace = saved_namespaces[0]
        elif namespaces_amount < 3 and saved_namespaces[1] == FACIAL_NS:
            namespace, facial = saved_namespaces
        elif namespaces_amount == 4 and saved_namespaces[0] in MINUS_NS:
            asset_type, asset, id_particle, for_anim = saved_namespaces
        else:
            logger.warning(
                "Unexpected amount of namespaces ({})"
                .format(namespaces_amount))

    asset_name = saved_asset_name
    if replace_asset:
        asset_name = replace_asset

    asset_id = 'id{}'.format(saved_asset_id)
    if replace_id:
        asset_id = 'id{}'.format(replace_id)

    replace_namespace = '_'.join((asset_name, asset_id))

    # Define item_candidate
    if namespace:
        if namespace != replace_namespace:
            item_candidate = item_candidate.replace(
                namespace, replace_namespace)

            item_candidate = item_candidate.replace(
                saved_asset_name, replace_asset)

    logger.debug('item_candidate: {}'.format(item_candidate))

    # Get core_name from item_candidate
    item_core_name = get_core_name_from_item(item_candidate)
    logger.debug('item_core_name: {}'.format(item_core_name))

    # If argument ignore_namespace is True, return only core_name
    if item_core_name and ignore_namespace:
        return item_core_name

    if not item_candidate:
        raise NameError(
            'Unable to find any suitable item_candidate from {}'
            .format(saved_item_long))

    logger.debug('item_candidate: {}'.format(item_candidate))

    if on_selection_only:
        if item_candidate not in on_selection_only:
            logger.warning(
                'item_candidate: {} exists in the scene but is not part of '
                'current selection and will therefore be ignored.'
                .format(item_candidate))
            return None
    return item_candidate


def check_item_candidate(item_candidate):
    valid_candidates = maya.cmds.ls(item_candidate, sn=True)

    if valid_candidates:
        return len(valid_candidates)
    else:
        return 0


def swap_name_parts(
        items, search_part=0, swap_part=1, search_strings=('l', 'r')):
    '''
    swap first name particle with second one if side comes first
    '''
    logger = _init_logger('swap_name_parts')
    rename = 0
    for item in items:
        logger.info('old_name: {}'.format(item))

        name_parts = item.split('_')

        new_name_parts = []
        for name_part in name_parts:
            new_name_parts.append(name_part)

        if name_parts[search_part] in search_strings:
            new_name_parts[search_part] = name_parts[swap_part]
            new_name_parts[swap_part] = name_parts[search_part]

        new_name = '_'.join(new_name_parts)
        logger.info('new_name: {}\n'.format(new_name))

        if new_name != item:
            maya.cmds.rename(item, new_name)
            rename += 1

    logger.info('Renamed {}/{} items'.format(rename, len(items)))
    return rename


def get_items_from_name_pattern(name_pattern):
    logger = logging.getLogger('|')
    logger.setLevel(logging.INFO)
    logger.debug('listing items from name_pattern {}...'.format(name_pattern))
    items = maya.cmds.ls(name_pattern, sn=True)
    logger.debug('found {} items'.format(len(items)))
    return items


def get_list_from_mel_string_array(string_array):
    new_list = string_array.split(' ')
    return new_list


def get_homonyms():
    items = maya.cmds.ls(sn=True)
    short_items = []
    for item in items:
        short_items.append(item.split('|')[-1])

    counted_items = {}
    for item in short_items:
        amount = short_items.count(item)
        if amount > 1:
            if item not in counted_items:
                counted_items[item] = amount

    return counted_items


def find_homonyms_inside_lists(list1, list2):
    long_list1 = []
    short_list1 = []
    long_list2 = []
    short_list2 = []
    for i1, i2 in zip(list1, list2):
        long_list1.append(maya.cmds.ls(i1, ln=True))
        long_list2.append(maya.cmds.ls(i2, ln=True))
        short_list1.append(maya.cmds.ls(i1, sn=True))
        short_list2.append(maya.cmds.ls(i2, sn=True))
    items1 = maya.cmds.ls(list1, sn=True)
    short_items1 = []
    for item1 in items1:
        short_items1.append(item1.split('|')[-1])
    items2 = maya.cmds.ls(list2, sn=True)
    short_items2 = []
    homonyms = []
    for item2 in items2:
        short_items2.append(item2.split('|')[-1])
        if items2 in short_items1:
            print 'One homonym has been found!'
            homonyms.append(items2)
    return homonyms


def filter_name(name, show_namespace=True, search_replace={}):

    filtered_name = ''
    if not show_namespace:
        filtered_name = name.split(':')[-1]

    if search_replace:
        for search, replace in search_replace.iteritems():
            filtered_name = filtered_name.replace(search, replace)

    return filtered_name
