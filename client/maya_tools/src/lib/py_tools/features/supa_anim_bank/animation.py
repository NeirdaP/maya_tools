import os
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.files import get_json_content, write_json_file

# Core - Maya
from smks_core.src.maya.core.animation.utils import (get_items_anim_data,
                                                     apply_anim_data_on_item)
from smks_core.src.maya.core.animation import get_selected_time_range
from smks_core.src.maya.core.nodes.naming.utils import check_item_candidate

from smks_core.src.maya.ui.messages import mPrint

# Core - Pipe
from smks_core.src.pipe import get_item_candidate


# sab_json
def get_property_from_json_file(property_key, json_file_path):
    json_dictionnary = get_json_content(json_file_path)
    property_value = json_dictionnary.get(property_key, None)

    return property_value


def get_duration_from_json_file(json_file_path):
    json_dictionnary = get_json_content(json_file_path)

    min_time = 0
    max_time = 0
    for key, value in json_dictionnary.items():
        LOGGER.debug('key:{}'.format(key))
        LOGGER.debug('value:{}'.format(value))

        if key == 'max_time':
            max_time = value
        if key == 'min_time':
            min_time = value

    duration = max_time - min_time
    LOGGER.debug('duration:{}'.format(duration))
    if duration < 0:
        raise ValueError('Duration should be either null or positive!')

    return duration


def get_anim_data_from_file(source_file_path=None):
    LOGGER.debug('get_anim_data_from_file()...')

    # Verify that source_file_path is not empty
    if not source_file_path:
        raise RuntimeError(
            "Can't import animation from an empty location.")

    # Check if source_file_path exists
    if not os.path.isfile(source_file_path):
        raise RuntimeError(
            "source_file_path '{}' doesn't exist."
            .format(source_file_path))

    anim_data = get_json_content(source_file_path)
    return anim_data


# Misc
def get_selected_time_range_min(playback_slider=None):
    return get_selected_time_range(playback_slider=playback_slider)[0]


def get_selected_time_range_max(playback_slider=None):
    return get_selected_time_range(playback_slider=playback_slider)[1]


def apply_anim_data(anim_data, replace_asset=None, replace_id=None,
                    use_short_name=True, ignore_namespace=False,
                    time_offset=0.0, on_selection_only=(),
                    progress_callback=None):
    """

    Args:
        anim_data:
        replace_asset:
        replace_id:
        use_short_name: Set to True to increase matching controller rate or
        False to avoid hierarchy mistakes
        ignore_namespace: Set to True to paste on controllers that are out of
        any namespace (Warning: may lead to name clash).
        time_offset:
        on_selection_only:
        progress_callback:

    Returns:

    """
    LOGGER.debug('anim_data: {}'.format(anim_data))
    LOGGER.debug('replace_id: {}'.format(replace_id))
    LOGGER.debug('use_short_name: {}'.format(use_short_name))
    LOGGER.debug('ignore_namespace: {}'.format(ignore_namespace))
    LOGGER.debug('time_offset: {}'.format(time_offset))

    saved_asset_id = anim_data.get('asset_id', '')
    saved_asset_name = anim_data.get('asset_name', '')
    saved_items = anim_data.get('items', {})
    saved_items_amount = len(saved_items)

    if progress_callback:
        progress_callback(progress=0, maximum=saved_items_amount)

    LOGGER.debug('saved_items_amount: {}'.format(saved_items_amount))

    read_items = 0
    missing_items = []
    name_clashing_items = []
    not_animated_items = []

    for general, general_data in anim_data.items():
        LOGGER.debug('general: {}'.format(general))
        LOGGER.debug('general_data: {}'.format(general_data))
        if general == 'items':
            # Open a new undo chunk (to allow proper undo on the whole
            # function)
            cmds.undoInfo(openChunk=True)
            for saved_item_long, data in general_data.items():

                LOGGER.debug('saved_item_long: {}'.format(saved_item_long))
                LOGGER.debug('data: {}'.format(data))

                item_candidate = get_item_candidate.get_best_item_candidate(
                    saved_item_long=saved_item_long,
                    saved_asset_id=saved_asset_id,
                    saved_asset_name=saved_asset_name,
                    replace_asset=replace_asset,
                    replace_id=replace_id,
                    use_short_name=use_short_name,
                    ignore_namespace=ignore_namespace,
                    on_selection_only=on_selection_only)
                LOGGER.debug(f'item_candidate: {item_candidate}')

                item_candidate_amount = check_item_candidate(item_candidate)

                if not item_candidate_amount:
                    missing_items.append(item_candidate)
                elif item_candidate_amount > 1:
                    name_clashing_items.append(item_candidate)
                elif item_candidate_amount == 1:
                    LOGGER.debug(f'time_offset: {time_offset}')
                    apply_success = apply_anim_data_on_item(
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

    LOGGER.debug(f'Total items read from file: {read_items}')

    # Close maya undo chunk
    cmds.undoInfo(closeChunk=True)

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
            LOGGER.debug('missing_items:')
            for item in missing_items:
                LOGGER.debug('    {}'.format(item))

        # Clashing Items
        if name_clashing_items:
            result += (
                '\nSome item have ambiguous name. Please select the items '
                'you want to import Animation Data onto to avoid clashes.')
            # Print clashing_items list
            LOGGER.debug('name_clashing_items:')
            for item in name_clashing_items:
                LOGGER.debug('    {}'.format(item))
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
            LOGGER.debug('not_animated_items:')
            for item in not_animated_items:
                LOGGER.debug('    {}'.format(item))
    else:
        result = (f'\nSuccesfully imported all the saved animation data '
                  f'({read_items}/{saved_items_amount}).')

    return result


# Import
def import_from_file(source_file_path, replace_asset=None, replace_id=None,
                     ignore_namespace=False, time_offset=0.0,
                     on_selection_only=[], progress_callback=None):

    LOGGER.debug('Importing Animation Data...')
    LOGGER.debug(f"source_file_path: '{source_file_path}'")
    LOGGER.debug(f'replace_id: {replace_id}')
    LOGGER.debug(f'ignore_namespace: {ignore_namespace}')
    LOGGER.debug(f'time_offset: {time_offset}')

    # Verify that source_file_path is not empty
    if not source_file_path:
        raise RuntimeError("Can't import animation from an empty location.")

    # Check if source_file_path exists
    if not os.path.isfile(source_file_path):
        raise RuntimeError(f"source_file_path '{source_file_path}' doesn't "
                           f"exist.\nImport aborted.")

    # Get data from file
    anim_data = get_anim_data_from_file(source_file_path)
    LOGGER.debug(f'anim_data: {anim_data}')

    # Get Import Settings - (WIP: use a dict for all the settings?)
    # import_settings = None

    if anim_data:
        # Apply data to current scene
        result = apply_anim_data(anim_data=anim_data,
                                 replace_asset=replace_asset,
                                 replace_id=replace_id,
                                 use_short_name=False,
                                 ignore_namespace=ignore_namespace,
                                 time_offset=time_offset,
                                 on_selection_only=on_selection_only,
                                 progress_callback=progress_callback)
        return result


# Export
def export_items(destination_file_path=None, author=None, user_input=None,
                 asset_name=None, asset_id=None, items_to_save=None,
                 min_time=None, max_time=None, progress_callback=None):

    LOGGER.debug('Exporting Animation Data...')
    LOGGER.debug('export_animation()...')
    LOGGER.debug(f'destination_file_path: {destination_file_path}')
    LOGGER.debug(f'items_to_save: {items_to_save}')
    LOGGER.debug(f'min_time: {min_time}')
    LOGGER.debug(f'max_time: {max_time}')

    # Verify that destination_file_path is not empty
    if not destination_file_path:
        raise RuntimeError("Can't export animation to an empty location.")

    # Check if destination_file_path already exists
    override = 1
    if os.path.isfile(destination_file_path):
        if override:
            cmds.warning(f"destination_file_path '{destination_file_path}'"
                              f" already exists.\n"
                              f"Overriding it...")
        else:
            raise RuntimeError(f"destination_file_path "
                               f"'{destination_file_path}' already exists.\n"
                               "Saving aborted.")

    # Get items to save
    if not items_to_save:
        raise RuntimeError("No item given to export animation from.")

    # get_items_anim_data #################################################
    if progress_callback:
        # 1: get_items_anim_data
        LOGGER.debug(f'progress_callback: {progress_callback}')
        progress_callback(maximum=10000, progress=0,
                          label_text='Getting items animation data...')

    anim_data = {
        'author': author,
        'user_input': user_input,
        'asset_name': asset_name,
        'asset_id': asset_id,
        'min_time': min_time,
        'max_time': max_time,
        'items': get_items_anim_data(items=items_to_save,
                                     min_time=min_time,
                                     max_time=max_time,
                                     progress_callback=progress_callback)}
    LOGGER.debug(f'anim_data: {anim_data}')

    # Write file ##########################################################
    if progress_callback:
        # 2: file
        progress_callback(maximum=10000, progress=9000, label_text='Writing '
                                                                   'file...')
    if write_json_file(anim_data, destination_file_path,
                       progress_callback=progress_callback):
        print('Successfully Exported Animation Data.')
        mPrint(destination_file_path)
        return True
    else:
        return False


def create_generic_bank_items():
    LOGGER.debug('Creating Generic Bank Items...')

    LOGGER.warning('Function Not Implemented Yet.')
