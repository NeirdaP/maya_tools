import os
import maya.cmds
import maya.mel
import logging
from supa.tools.lib.py_tools import supa_json
from supa.tools.lib.py_tools.maya import animation, name, scene
from supa.tools.lib.py_tools.pipe import get_item_candidate

# reload(scene)
# reload(animation)
# reload(name)
# reload(get_item_candidate)


# sab_json
def get_property_from_json_file(property_key, json_file_path):
    json_dictionnary = supa_json.get_dict_from_file(json_file_path)
    property_value = json_dictionnary.get(property_key, None)

    return property_value


def get_duration_from_json_file(json_file_path):
    logger = logging.getLogger('get_duration_from_json_file')
    logger.setLevel(logging.INFO)
    json_dictionnary = supa_json.get_dict_from_file(json_file_path)

    min_time = 0
    max_time = 0
    for key, value in json_dictionnary.iteritems():
        logger.debug('key:{}'.format(key))
        logger.debug('value:{}'.format(value))

        if key == 'max_time':
            max_time = value
        if key == 'min_time':
            min_time = value

    duration = max_time - min_time
    logger.debug('duration:{}'.format(duration))
    if duration < 0:
        raise ValueError('Duration should be either null or positive!')

    return duration


def get_anim_data_from_file(source_file_path=None):
    logger = logging.getLogger('get_anim_data_from_file')
    logger.setLevel(logging.INFO)
    logger.debug('get_anim_data_from_file()...')

    # Verify that source_file_path is not empty
    if not source_file_path:
        raise RuntimeError(
            "Can't import animation from an empty location.")

    # Check if source_file_path exists
    if not os.path.isfile(source_file_path):
        raise RuntimeError(
            "source_file_path '{}' doesn't exist."
            .format(source_file_path))

    anim_data = supa_json.get_dict_from_file(source_file_path)
    return anim_data


# Misc
def get_selected_time_range_min(playback_slider=None):
    return animation.get_selected_time_range(
        playback_slider=playback_slider)[0]


def get_selected_time_range_max(playback_slider=None):
    return animation.get_selected_time_range(
        playback_slider=playback_slider)[1]


def apply_anim_data(
        anim_data,
        replace_asset=None,
        replace_id=None,
        use_short_name=True,
        ignore_namespace=False,
        time_offset=0.0,
        on_selection_only=[],
        progress_callback=None):

    '''
    - Set use_short_name to True to increase matching controller rate or
    False to avoid hierarchy mistakes
    - Set ignore_namespace to True to paste on controllers that are out of
    any namespace (Warning: may lead to name clash).
    '''

    logger = logging.getLogger('apply_anim_data')
    logger.setLevel(logging.INFO)

    logger.debug('anim_data: {}'.format(anim_data))
    logger.debug('replace_id: {}'.format(replace_id))
    logger.debug('use_short_name: {}'.format(use_short_name))
    logger.debug('ignore_namespace: {}'.format(ignore_namespace))
    logger.debug('time_offset: {}'.format(time_offset))

    saved_asset_id = anim_data.get('asset_id', '')
    saved_asset_name = anim_data.get('asset_name', '')
    saved_items = anim_data.get('items', {})
    saved_items_amount = len(saved_items)

    if progress_callback:
        progress_callback(progress=0, maximum=saved_items_amount)

    logger.debug(
        'saved_items_amount: {}'.format(saved_items_amount))

    read_items = 0
    missing_items = []
    name_clashing_items = []
    not_animated_items = []

    for general, general_data in anim_data.iteritems():
        logger.debug('general: {}'.format(general))
        logger.debug('general_data: {}'.format(general_data))
        if general == 'items':
            # Open a new undo chunk (to allow proper undo on the whole
            # function)
            maya.cmds.undoInfo(openChunk=True)
            for saved_item_long, data in general_data.iteritems():

                logger.debug(
                    'saved_item_long: {}'
                    .format(saved_item_long))
                logger.debug('data: {}'.format(data))

                item_candidate = get_item_candidate.get_best_item_candidate(
                    saved_item_long=saved_item_long,
                    saved_asset_id=saved_asset_id,
                    saved_asset_name=saved_asset_name,
                    replace_asset=replace_asset,
                    replace_id=replace_id,
                    use_short_name=use_short_name,
                    ignore_namespace=ignore_namespace,
                    on_selection_only=on_selection_only)
                logger.debug(
                    'item_candidate: {}'.format(item_candidate))

                item_candidate_amount = name.check_item_candidate(
                    item_candidate=item_candidate)

                if not item_candidate_amount:
                    missing_items.append(item_candidate)
                elif item_candidate_amount > 1:
                    name_clashing_items.append(item_candidate)
                elif item_candidate_amount == 1:
                    logger.debug('time_offset: {}'.format(time_offset))
                    apply_success = animation.apply_anim_data_on_item(
                        item=item_candidate,
                        data=data,
                        replace_asset=replace_asset,
                        replace_id=replace_id,
                        use_short_name=use_short_name,
                        ignore_namespace=ignore_namespace,
                        time_offset=time_offset)

                    if not apply_success:
                        not_animated_items.append(item_candidate)
                    else:
                        read_items += 1
                        if progress_callback:
                            # emit progress signal...
                            progress_callback(progress=read_items)

    logger.info('Total items read from file: {}'.format(read_items))

    # Close maya undo chunk
    maya.cmds.undoInfo(closeChunk=True)

    # read_items diagnosis:
    # Does all, only some, or none of the items have been read?
    # Produce a result string to return in order to inform user
    result = ''
    # Check if some items are missing or if some items were clashing
    if missing_items or name_clashing_items or not_animated_items:
        # Missing Items
        if missing_items:
            # Calculate found items from missing items amount
            found_items = read_items - len(missing_items)

            # Check if all items were missing or not
            if len(missing_items) == saved_items_amount:
                result += (
                    '\nUnable to find any destination controller to import the'
                    ' Animation Data onto.')
            else:
                result += (
                    '\nSuccesfully imported some of the saved animation data '
                    '({}/{}).'.format(found_items, saved_items_amount))
            # Print missing items list
            logger.info('missing_items:')
            for item in missing_items:
                logger.info('    {}'.format(item))

        # Clashing Items
        if name_clashing_items:
            result += (
                '\nSome item have ambiguous name. Please select the items '
                'you want to import Animation Data onto to avoid clashes.')
            # Print clashing_items list
            logger.info('name_clashing_items:')
            for item in name_clashing_items:
                logger.info('    {}'.format(item))
        # Not Animated Items
        if not_animated_items:
            # Calculate found items from missing items amount
            result += (
                '\nSuccesfully imported {}/{} from the saved animation '
                'data'.format(read_items, saved_items_amount))
            not_animated_amount = len(not_animated_items)
            result += (
                '\n({}/{} saved items had no animation data)'
                .format(not_animated_amount, saved_items_amount))
            # Print not animated items list
            logger.info('not_animated_items:')
            for item in not_animated_items:
                logger.info('    {}'.format(item))
    else:
        result = (
            '\nSuccesfully imported all the saved animation data ({}/{}).'
            .format(read_items, saved_items_amount))

    return result


# Import
def import_from_file(
        source_file_path,
        replace_asset=None,
        replace_id=None,
        ignore_namespace=False,
        time_offset=0.0,
        on_selection_only=[],
        progress_callback=None):

    logger = logging.getLogger('import_from_file')
    logger.setLevel(logging.INFO)

    logger.info('Importing Animation Data...')
    logger.debug("source_file_path: '{}'".format(source_file_path))
    logger.debug('replace_id: {}'.format(replace_id))
    logger.debug('ignore_namespace: {}'.format(ignore_namespace))
    logger.debug('time_offset: {}'.format(time_offset))

    # Verify that source_file_path is not empty
    if not source_file_path:
        raise RuntimeError(
            "Can't import animation from an empty location.")

    # Check if source_file_path exists
    if not os.path.isfile(source_file_path):
        raise RuntimeError(
            "source_file_path '{}' doesn't exist."
            "\nImport aborted.".format(source_file_path))

    # Get data from file
    anim_data = get_anim_data_from_file(source_file_path)
    logger.debug('anim_data: {}'.format(anim_data))

    # Get Import Settings - (WIP: use a dict for all the settings?)
    # import_settings = None

    if anim_data:
        # Apply data to current scene
        result = apply_anim_data(
            anim_data=anim_data,
            replace_asset=replace_asset,
            replace_id=replace_id,
            use_short_name=False,
            ignore_namespace=ignore_namespace,
            time_offset=time_offset,
            on_selection_only=on_selection_only,
            progress_callback=progress_callback)

        return result


# Export
def export_items(
        destination_file_path=None,
        author=None,
        user_input=None,
        asset_name=None,
        asset_id=None,
        items_to_save=None,
        min_time=None,
        max_time=None,
        progress_callback=None):

    logger = logging.getLogger('export_items')
    logger.setLevel(logging.INFO)

    logger.info('Exporting Animation Data...')
    logger.debug('export_animation()...')
    logger.debug(
        'destination_file_path:'.format(destination_file_path))
    logger.debug('items_to_save', items_to_save)
    logger.debug('min_time:'.format(min_time))
    logger.debug('max_time:'.format(max_time))

    # Verify that destination_file_path is not empty
    if not destination_file_path:
        raise RuntimeError(
            "Can't export animation to an empty location.")

    # Check if destination_file_path already exists
    override = 1
    if os.path.isfile(destination_file_path):
        if override:
            maya.cmds.warning(
                "destination_file_path '{}' already exists."
                "\nOverriding it..."
                .format(destination_file_path))
        else:
            raise RuntimeError(
                "destination_file_path '{}' already exists."
                "\nSaving aborted."
                .format(destination_file_path))

    # Get items to save
    if not items_to_save:
        raise RuntimeError(
            "No item given to export animation from.")

    # get_items_anim_data #################################################
    if progress_callback:
        # 1: get_items_anim_data
        logger.debug(
            'progress_callback: {}'.format(progress_callback))
        progress_callback(
            maximum=10000,
            progress=0,
            label_text='Getting items animation data...')

    anim_data = {}
    anim_data['author'] = author
    anim_data['user_input'] = user_input
    anim_data['asset_name'] = asset_name
    anim_data['asset_id'] = asset_id
    # anim_data['space'] = space
    anim_data['min_time'] = min_time
    anim_data['max_time'] = max_time
    anim_data['items'] = animation.get_items_anim_data(
        items=items_to_save,
        min_time=min_time,
        max_time=max_time,
        progress_callback=progress_callback)

    logger.debug('anim_data: {}'.format(anim_data))

    # Write file ##########################################################
    if progress_callback:
        # 2: file
        progress_callback(
            maximum=10000,
            progress=9000,
            label_text='Writing file...')
    if supa_json.write_file(
            anim_data,
            destination_file_path,
            progress_callback=progress_callback):
        print 'Succesfully Exported Animation Data.'
        scene.mPrint(destination_file_path)
        return True
    else:
        return False


def create_generic_bank_items():
    logger = logging.getLogger('create_generic_bank_items')
    logger.setLevel(logging.INFO)

    logger.info('Creating Generic Bank Items...')

    message_logger = logging.getLogger('SAB')
    message_logger.warning('Function Not Implemented Yet.')
