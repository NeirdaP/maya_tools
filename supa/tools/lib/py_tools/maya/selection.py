import maya.cmds
import logging
from supa.tools.lib.py_tools.maya import name
from supa.tools.lib.py_tools.maya import scene

reload(name)
reload(scene)

SPACE = ' ' * 4
LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


def track_select_order():
    LOGGER.info('Now Tracking The Selection Order...')
    maya.cmds.headsUpMessage('Now Tracking The Selection Order...')
    maya.cmds.selectPref(trackSelectionOrder=True)


def get_controllers_from_namespaces_seq(ns_seq, anim_suffix='*_anim'):
    logger = logging.getLogger('get_controllers_from_namespaces_seq')
    logger.setLevel(logging.INFO)

    logger.debug('ns_seq: {}'.format(ns_seq))

    body_controllers_pattern = name.get_pattern_from_name_parts(
        ns_seq, anim_suffix)
    controllers = maya.cmds.ls(body_controllers_pattern)

    logger.debug(
        '{}controllers: {}'.format(SPACE, controllers))
    for controller in controllers:
        logger.debug('{} - {}'.format(SPACE * 2, controller))
    return controllers


def select_controllers(
        pattern='all', anim_suffix='*_anim', facial_namespace='facial'):
    '''
    Select all maya items by name, following this pattern example:
    'Character_id0:*_anim'
    'Character_id0:facial:*_anim'
    '''

    logger = logging.getLogger('select_controllers')
    logger.setLevel(logging.INFO)

    # Get namespace_seqs
    logger.debug('Getting namespace_seqs from selection...')
    namespace_seqs = name.get_namespaces_from_items(get_selected_items())
    logger.debug('namespace_seqs: {}'.format(namespace_seqs))
    for ns_seq in namespace_seqs:
        logger.debug('{} - {}'.format(SPACE, ns_seq))
    if not namespace_seqs:
        logger.warning('No namespace found from selection.')

    # Add Optionnal Facial Namespace
    logger.debug('Adding facial_namespace if necessary...')
    body_namespace_seqs = []
    facial_namespace_seqs = []
    if pattern in ('all', facial_namespace):
        for ns_seq in namespace_seqs:
            logger.debug('{} - {}'.format(SPACE, ns_seq))
            if ns_seq:
                if facial_namespace not in ns_seq:
                    body_namespace_seqs.append(ns_seq)
                    new_seq = list(ns_seq)
                    new_seq.append(facial_namespace)
                    facial_namespace_seqs.append(new_seq)
                else:
                    facial_namespace_seqs.append(ns_seq)
    logger.debug('body_namespace_seqs: {}'.format(body_namespace_seqs))
    for ns_seq in body_namespace_seqs:
        logger.debug('{} - {}'.format(SPACE, ns_seq))

    logger.debug('facial_namespace_seqs: {}'.format(facial_namespace_seqs))
    for ns_seq in facial_namespace_seqs:
        logger.debug('{} - {}'.format(SPACE, ns_seq))

    # Get controllers from namespace sequences
    assets = []
    body_controllers = []
    for body_namespace_seq in body_namespace_seqs:
        logger.debug('body_namespace_seq: {}'.format(body_namespace_seq))
        controllers = get_controllers_from_namespaces_seq(
            body_namespace_seq, anim_suffix)
        assets.append(':'.join(body_namespace_seq))
        if controllers:
            body_controllers.extend(controllers)
    logger.debug('body_controllers ({}):'.format(len(body_controllers)))
    for controller in body_controllers:
        logger.debug('{} - {}'.format(SPACE, controller))

    facial_controllers = []
    for facial_namespace_seq in facial_namespace_seqs:
        logger.debug('facial_namespace_seq: {}'.format(facial_namespace_seq))
        controllers = get_controllers_from_namespaces_seq(
            facial_namespace_seq, anim_suffix)
        if controllers:
            facial_controllers.extend(controllers)
    logger.debug('facial_controllers ({}):'.format(len(facial_controllers)))
    for controller in facial_controllers:
        logger.debug('{} - {}'.format(SPACE, controller))

    # Get Controllers to select -----------------------------------------------
    controllers = []
    if pattern == 'all':
        controllers = body_controllers + facial_controllers
    elif pattern == 'facial':
        controllers = facial_controllers
    elif pattern == 'body':
        controllers = body_controllers
    logger.debug('controllers: {}'.format(controllers))

    maya.cmds.select(controllers, r=True)
    selected = maya.cmds.ls(sl=True)

    sel_amount = len(selected)
    ctrl_amount = len(controllers)
    assets_amount = len(assets)

    plural = False
    if sel_amount > 1:
        plural = True

    assets_plural = False
    if assets_amount > 1:
        assets_plural = True

    if sel_amount != ctrl_amount:
        logger.warning(
            "Selected only {}/{} found controller{} '{}'."
            .format(sel_amount, ctrl_amount, 's' * plural, assets))
    else:
        logger.info(
            "Selected {} controller{} from {} asset{}: {}.".format(
                sel_amount,
                's' * plural,
                assets_amount,
                's' * assets_plural,
                assets))


def select_replaced_items(items=[], search='', replace=''):
    if not items:
        scene.mPrint("items argument can not be empty!")

    if search == '' and replace == '':
        scene.mPrint(
            "Both search and replace are empty!"
            " select_replaced_items() aborted.")

    replaced_items = name.get_replaced_items(items, search, replace)
    maya.cmds.select(replaced_items, r=True)


def select_items(items=[], replace=True):
    LOGGER.debug('Items ({}):'.format(len(items)))
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))
    maya.cmds.select(items, replace=replace)


def get_selected_items(os=False, fl=False, orderedSelection=False, typ=None):
    logger = logging.getLogger('get_selected_items')
    logger.setLevel(logging.INFO)

    ls_arguments = {
        'fl': fl,
        'sl': True,
        # 'sn': True,
        'long': True,
    }
    if os or orderedSelection:
        ls_arguments['sl'] = False
        ls_arguments['os'] = True

    if typ:
        ls_arguments['typ'] = typ
    logger.debug('ls_arguments: {}'.format(ls_arguments))

    selected_items = maya.cmds.ls(**ls_arguments)
    logger.debug('selected_items: {}'.format(selected_items))
    return selected_items


def get_selected_edges():
    return maya.cmds.filterExpand(sm=32)


def get_selected_transforms(from_components=True):
    '''
        Returns every transform that is selected or associated with selected
        items such as components
        Return strictly selected transforms if from_components is set to False
    '''
    strictly_transforms = maya.cmds.ls(type='transform', sl=True)
    if not from_components:
        return strictly_transforms

    selected_items = get_selected_items()
    transforms = []
    for item in selected_items:
        transform = item.split('.')[0]
        if transform not in transforms:
            transforms.append(transform)
    return transforms


def get_selected_meshes():
    logger = logging.getLogger('get_selected_meshes')
    logger.setLevel(logging.INFO)
    selected_items = get_selected_items()
    mesh_transforms = []
    for item in selected_items:
        logger.debug('{}- {}'.format(SPACE, item))
        shapes = maya.cmds.listRelatives(item, shapes=True)
        logger.debug('{}shapes:'.format(SPACE * 2))
        if shapes:
            for shape in shapes:
                logger.debug('{}- {}'.format(SPACE * 3, shape))
                if maya.cmds.objectType(shape) == 'mesh':
                    mesh_transforms.append(item)
    amount = 0
    plural = ''

    meshes = set(mesh_transforms)
    if meshes:
        amount = len(meshes)
        if amount > 1:
            plural = 'es'
    logger.debug('Found {} mesh{} from selection'.format(amount, plural))
    for mesh in meshes:
        logger.debug('{}- {}'.format(SPACE, mesh))
    return list(meshes)


def get_selected_items_of_type(typ, orderedSelection=False):
    logger = logging.getLogger('get_selected_items_of_type')
    logger.setLevel(logging.INFO)
    selected_items = get_selected_items(orderedSelection=orderedSelection)
    logger.info('selected_items: {}'.format(selected_items))
    transforms = []
    for item in selected_items:
        logger.debug('{}- {}'.format(SPACE, item))
        shapes = maya.cmds.listRelatives(item, shapes=True, typ=typ)
        logger.debug('{}shapes:'.format(SPACE * 2))
        if shapes and item not in transforms:
            transforms.append(item)
    amount = 0
    plural = ''

    # transforms = set(matching_transforms)
    if transforms:
        amount = len(transforms)
        if amount > 1:
            plural = 'es'
    LOGGER.info(
        "Found {} transform{} of type '{}' from selection".format(
            amount, plural, typ))
    for transform in transforms:
        logger.debug('{}- {}'.format(SPACE, transform))
    return list(transforms)


def get_selected_joints():
    selected_joints = []
    for item in get_selected_items():
        if maya.cmds.objectType(item) == 'joint':
            selected_joints.append(item)
    return selected_joints


def get_selected_sets():
    return maya.cmds.ls(sl=True, type='objectSet')


def get_selected_attributes(
        main=True, shape=True, history=True, output=True):
    logger = logging.getLogger('get_selected_attributes')
    logger.setLevel(logging.DEBUG)

    channel_box = 'mainChannelBox'
    return_list = []

    settings = []

    fields = []
    if main:
        fields.append('main')
    if shape:
        fields.append('shape')
    if history:
        fields.append('history')
    if output:
        fields.append('output')
    for field in fields:
        settings.append(
            (
                '{}ObjectList'.format(field),
                'selected{}Attributes'.format(field.capitalize())))
    logger.debug('settings:')
    for obj_setting, attr_setting in settings:
        logger.debug("{}- '{}'".format(SPACE, obj_setting))

        # Get Objects
        logger.debug("{}Getting '{}'...".format(SPACE * 2, obj_setting))
        object_dict = {'query': True}
        object_dict[obj_setting] = True
        objects = maya.cmds.channelBox(channel_box, **object_dict)

        if objects:
            logger.debug(
                "{}found {} objects in '{}'".format(
                    SPACE * 2, len(objects), obj_setting))

            # Get Attributes
            logger.debug("{}Getting '{}'...".format(SPACE * 3, attr_setting))
            attributes_dict = {'query': True}
            attributes_dict[attr_setting] = True
            attributes = maya.cmds.channelBox(
                channel_box, **attributes_dict)

            if attributes:
                logger.debug(
                    "{}found {} attributes in '{}'".format(
                        SPACE * 3, len(attributes), attr_setting))
                for obj in objects:
                    for attr in attributes:
                        return_list.append('.'.join((obj, attr)))
        else:
            logger.debug(
                "{}No object could be found from '{}'".format(
                    SPACE * 2, attr_setting))

    logger.debug('return_list: {}'.format(return_list))
    return return_list
