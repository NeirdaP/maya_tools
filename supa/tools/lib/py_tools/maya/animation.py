import traceback
import logging
import maya.cmds
import pprint
from . import lib
reload(lib)

SPACE = ' ' * 4


def remove_anim_curves(anim_set_name='anim_set'):
    '''
    Hook script that removes time animation curves from the current scene
    In 'minuscule' remove_mode: Only removes animation curves that are
    connected to members of ctrl_set
    '''
    logger = logging.getLogger('remove_anim_curves')
    logger.setLevel(logging.INFO)

    logger.debug('Querying remove_mode...')
    remove_mode = 'minuscule'
    logger.debug("remove_mode: '{}'...".format(remove_mode))

    if remove_mode == 'minuscule':
        logger.debug('    Looking for ctrl_set...')
        ctrl_set = ''
        if maya.cmds.objExists('controls_set'):
            ctrl_set = 'controls_set'
        elif maya.cmds.objExists(anim_set_name):
            ctrl_set = anim_set_name
        else:
            logger.warning('There\'s no set for controllers !!')
            return
        logger.debug('{}ctrl_set: %s'.format(SPACE, ctrl_set))
        logger.debug('{}Selecting ctrl_set...'.format(SPACE))
        maya.cmds.select(ctrl_set, r=True)
        ctrls = maya.cmds.ls(sl=True)

        if ctrls:
            logger.debug('        {}'.format(ctrls))
            for ctrl in ctrls:
                logger.debug('{}Found ctrl: {}'.format(SPACE * 4, ctrl))
                keyable_attributes = maya.cmds.listAttr(
                    ctrl, k=True, c=True, u=True)
                if keyable_attributes:
                    if len(keyable_attributes):
                        for keyable_attribute in keyable_attributes:
                            logger.debug(
                                'Found keyable_attribute: {} '
                                .format(keyable_attribute))
                            logger.debug('Computing full_name_attr...')
                            full_name_attr = ctrl + '.' + keyable_attribute

                            logger.debug(
                                '{}full_name_attr: {}'
                                .format(SPACE * 2, full_name_attr))

                            if maya.cmds.objExists(full_name_attr):
                                logger.debug(
                                    "{}object: '{}' exists"
                                    .format(SPACE * 2, full_name_attr))
                                connections = maya.cmds.listConnections(
                                    full_name_attr, d=False, s=True)
                                if connections:
                                    for connection in connections:
                                        logger.debug(
                                            '{}Found connection: %s'
                                            .format(SPACE * 11, connection))

                                        connection_type = maya.cmds.nodeType(
                                            connection)
                                        logger.debug(
                                            '{}connection_type: {}'
                                            .format(
                                                SPACE * 11, connection_type))

                                        if maya.cmds.nodeType(connection) in \
                                                [
                                                    'animCurveTA',
                                                    'animCurveTL',
                                                    'animCurveTT',
                                                    'animCurveTU']:
                                            logger.debug(
                                                '{}Deleting connection: {}...'
                                                .format(
                                                    SPACE * 12, connection))
                                            maya.cmds.delete(connection)

    else:
        logger.debug('{}Removing Anim Curves...'.format(SPACE * 2))
        maya.cmds.currentTime(0)
        maya.cmds.select(clear=True)
        anim_curves = maya.cmds.ls(
            typ=("animCurveTL", "animCurveTU", "animCurveTA", "animCurveTT"))
        count = 0
        for anim_curve in anim_curves:
            logger.debug(
                "{}deleting anim_curve '{}'...".format(SPACE * 3, anim_curve))
            maya.cmds.delete(anim_curve)
            if maya.cmds.objExists(anim_curve):
                logger.error(
                    "anim_curve '{}' could not be deleted.".format(anim_curve))
            else:
                logger.info(
                    "anim_curve '{}' has been succesfully deleted."
                    .format(anim_curve))
                count += 1

        logger.info(
            '{}/{} Anim Curves Removed.\n'.format(count, len(anim_curves)))


def _init_logger(function_name):
    logger = logging.getLogger('{}.{}'.format(__name__, function_name))
    logger.setLevel(logging.INFO)
    return logger


# Animation
def get_current_frame():
    current_frame = maya.cmds.currentTime(q=True)
    return current_frame


def get_current_time_range_min():
    min_time = maya.cmds.playbackOptions(q=True, minTime=True)
    return min_time


def get_current_time_range_max():
    max_time = maya.cmds.playbackOptions(q=True, maxTime=True)
    return max_time


def get_global_time_range_min():
    global_min_time = maya.cmds.playbackOptions(
        q=True, animationStartTime=True)
    return global_min_time


def get_global_time_range_max():
    global_max_time = maya.cmds.playbackOptions(
        q=True, animationEndTime=True)
    return global_max_time


def get_playback_slider():
    return maya.mel.eval('$temp_variable = $gPlayBackSlider')


def get_selected_time_range(playback_slider=None):
    if not playback_slider:
        playback_slider = maya.mel.eval(
            '$temp_variable = $gPlayBackSlider')

    selected_time_range = maya.cmds.timeControl(
        playback_slider, query=True, rangeArray=True)

    return selected_time_range


def get_item_anim_data(
        item=None, min_time=None, max_time=None, progress_callback=None):
    logger = _init_logger('get_item_anim_data')
    logger.debug('item: {}'.format(item))
    logger.debug('min_time: {}'.format(min_time))
    logger.debug('max_time: {}'.format(max_time))
    logger.debug('progress_callback: {}'.format(progress_callback))

    if not item:
        raise RuntimeError('No item given.')
    if not isinstance(item, basestring):
        raise RuntimeError('item is not of expected type basestring.')
    if not min_time:
        raise RuntimeError('No min_time given.')
    if not max_time:
        raise RuntimeError('No max_time given.')

    if max_time < min_time:
        raise RuntimeError('max_time can not be smaller then min_time.')

    if maya.cmds.objExists(item) == 0:
        raise RuntimeError("item '{}' does not exist".format(item))

    logger.debug('Listing item attrs...')
    item_attrs = maya.cmds.listAttr(item, keyable=True)
    logger.debug('item_attrs'.format(item_attrs))

    if progress_callback:
        sub_chunk = 1000
        progress_step = sub_chunk / 2
        progress = progress_callback(query='progress')

    # Progress chunk 1 ----------------------------------------------------
    item_valid_attrs = []

    for attr in item_attrs:
        full_name_attr = '{}.{}'.format(item, attr)

        attr_type = maya.cmds.getAttr(full_name_attr, type=True)
        attr_locked = maya.cmds.getAttr(full_name_attr, lock=True)
        attr_settable = maya.cmds.getAttr(full_name_attr, settable=True)
        logger.debug('attr_type: {}'.format(attr_type))
        if attr_type == 'double3':
            # raise RuntimeError('double3 attribute detected: {}'.format(attr))
            logger.warning('double3 attribute detected: {}'.format(attr))
        type_exceptions = ('string', 'double3')

        if attr_type in type_exceptions:
            logger.debug(
                "attribute '{}' is of type 'string' and will be ignored."
                .format(full_name_attr))
        elif attr_locked:
            logger.debug(
                "attribute '{}' is locked and will be ignored."
                .format(full_name_attr))
        elif not attr_settable:
            logger.debug(
                "attribute '{}' is not settable (already locked?) "
                "and will be ignored."
                .format(full_name_attr))
        else:
            item_valid_attrs.append(attr)

    if not item_valid_attrs:
        maya.cmds.warning(
            "item '{}' has no valid attribute to export".format(item))
        return None

    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    # Progress chunk 2 ----------------------------------------------------
    anim_data = {}
    for attr in item_valid_attrs:
        logger.debug('attr: {}'.format(attr))

        full_name_attr = '{}.{}'.format(item, attr)
        logger.debug('full_name_attr: {}'.format(full_name_attr))

        keyframe_args = [
            'frames',
            'breakdown'
        ]
        keyframe_data = {}

        keytangent_args = [
            'inAngle',
            'outAngle',
            'inTangentType',
            'outTangentType',
            'inWeight',
            'outWeight',
            'lock',
            'weightLock',
            'weightedTangents'
        ]
        keytangent_data = {}

        infinity_args = [
            'preInfinite',
            'postInfinite'
        ]
        infinity_data = {}

        # simplifying frames to integers
        # (ignoring every sub-sampling tmp - WIP - wip - TMP )
        int_min = int(min_time)
        int_max = int(max_time)
        time_range = (int_min, int_max)

        # check if an animation curve is connected to the attribute
        logger.debug('Looking for a curve node...')
        anim_curve_node = maya.cmds.findKeyframe(
            full_name_attr, curve=True)
        logger.debug('anim_curve_node: {}'.format(anim_curve_node))
        if anim_curve_node:
            shared_arguments = {'query': True}
            for argument in infinity_args:
                infinity_arguments = {}
                infinity_arguments.update(shared_arguments)
                infinity_arguments.update({argument: True})
                infinity_data[argument] = maya.cmds.setInfinity(
                    full_name_attr, **infinity_arguments)
                logger.debug(
                    'infinity_data[{}]: {}'
                    .format(argument, infinity_data[argument]))

            logger.debug('infinity_data: {}'.format(infinity_data))

            shared_arguments.update({'time': time_range})
            for argument in keyframe_args:
                keyframe_arguments = {}
                keyframe_arguments.update(shared_arguments)
                if argument != 'frames':
                    keyframe_arguments.update({argument: True})
                logger.debug(
                    'keyframe_arguments: {}'
                    .format(keyframe_arguments))

                keyframe_data[argument] = maya.cmds.keyframe(
                    full_name_attr, **keyframe_arguments)
                logger.debug(
                    'keyframe_data[{}]: {}'
                    .format(argument, keyframe_data[argument]))

            logger.debug('keyframe_data: {}'.format(keyframe_data))

            for argument in keytangent_args:
                keytangent_arguments = {}
                keytangent_arguments.update(shared_arguments)
                keytangent_arguments.update({argument: True})
                keytangent_data[argument] = maya.cmds.keyTangent(
                    full_name_attr, **keytangent_arguments)
                logger.debug(
                    'keytangent_data[{}]: {}'
                    .format(argument, keytangent_data[argument]))

            logger.debug('keytangent_data: {}'.format(keytangent_data))

        else:
            keyframe_data['frames'] = [int_min]

        # Update keyframe_data['values'] from keyframe_data['frames']
        keyframe_data['values'] = []

        # When keyframe_data['frames'] is None
        if keyframe_data['frames']:
            for frame in keyframe_data['frames']:
                value = maya.cmds.getAttr(full_name_attr, time=frame)
                value_type = type(value)
                logger.debug('value_type: {}'.format(value_type))
                if type(value) is list:
                    logger.debug('value_type: {}'.format(value_type))
                    logger.warning(
                        "list() value detected. Keeping only first value.")
                keyframe_data['values'].append(value)

        # Print Updated keyframe_data
        logger.debug('keyframe_data: {}'.format(keyframe_data))

        # Add key_data to anim_data[attr]
        anim_data[attr] = {
            'keyframe_data': {},
            'keytangent_data': {},
            'infinity_data': {}
        }
        anim_data[attr]['keyframe_data'] = keyframe_data
        anim_data[attr]['keytangent_data'] = keytangent_data
        anim_data[attr]['infinity_data'] = infinity_data

    logger.debug('anim_data: {}'.format(anim_data))

    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    return anim_data


def get_items_anim_data(
        items=None, min_time=None, max_time=None, progress_callback=None):
    logger = _init_logger('get_items_anim_data')

    logger.debug('get_items_anim_data()...')
    logger.debug('items: {}'.format(items))
    logger.debug('min_time: {}'.format(min_time))
    logger.debug('max_time: {}'.format(max_time))

    if not items:
        raise RuntimeError('No item given.')
    if not min_time:
        raise RuntimeError('No min_time given.')
    if not max_time:
        raise RuntimeError('No max_time given.')

    if progress_callback:
        sub_chunk = 9000
        logger.debug('sub_chunk: {}'.format(sub_chunk))

        progress_step = sub_chunk / len(items)
        logger.debug('progress_step: {}'.format(progress_step))

        if not progress_step:
            raise RuntimeError("Progress step is null.")

        progress = progress_callback(query='progress')
        progress_callback(progress=progress)

    anim_keys = {}

    for item in items:
        item_ln_list = maya.cmds.ls(item, long=True)
        if len(item_ln_list) != 1:
            raise RuntimeError(
                "More than 1 item has short name '{}'".format(item))
        item_ln = item_ln_list[0]

        item_anim_data = get_item_anim_data(
            item=item_ln, min_time=min_time, max_time=max_time)

        if item_anim_data:
            anim_keys.update(
                {
                    item_ln: item_anim_data
                }
            )

        if progress_callback:
            progress += progress_step
            logger.debug('progress: {}'.format(progress))
            progress_callback(progress=progress)

    return anim_keys


def apply_anim_data_on_item(
        saved_asset_name=None,
        saved_asset_id=None,
        item=None,
        data=None,
        replace_asset=None,
        replace_id=None,
        use_short_name=True,
        ignore_namespace=False,
        time_offset=0.0):

    logger = _init_logger('apply_anim_data_on_item')
    warning_logger = logging.getLogger()
    warning_logger.setLevel(logging.INFO)
    logger.debug('saved_asset_name: {}'.format(saved_asset_name))
    logger.debug('saved_asset_id: {}'.format(saved_asset_id))
    logger.debug('item: {}'.format(item))
    logger.debug('data: {}'.format(data))
    logger.debug('replace_asset: {}'.format(replace_asset))
    logger.debug('replace_id: {}'.format(replace_id))
    logger.debug('use_short_name: {}'.format(use_short_name))
    logger.debug('time_offset: {}'.format(time_offset))

    if not data:
        raise RuntimeError('Empty data.')

    if not item:
        raise RuntimeError('Empty item.')

    for attr, attr_data in data.iteritems():
        logger.debug('    attr: {}'.format(attr))

        logger.debug('        attr_data:')
        for data, value in attr_data.iteritems():
            logger.debug('            [{}]: {}'.format(data, value))

        frames = attr_data['keyframe_data'].get(
            'frames', [])
        values = attr_data['keyframe_data'].get(
            'values', [])

        # Get Stored keytangent_data
        keytangent_data = attr_data.get(
            'keytangent_data', {})
        logger.debug('        keytangent_data:')
        for data, value in keytangent_data.iteritems():
            logger.debug('            [{}]: {}'.format(data, value))

        # Get Stored infinity_data
        infinity_data = attr_data.get('infinity_data', {})
        logger.debug('        infinity_data:')
        for data, value in infinity_data.iteritems():
            logger.debug('            [{}]: {}'.format(data, value))

        preInfinite = infinity_data.get(
            'preInfinite', 'constant')
        postInfinite = infinity_data.get(
            'postInfinite', 'constant')

        # Get Stored breakdowns data
        breakdowns = attr_data['keyframe_data'].get(
            'breakdown', [])
        if breakdowns:
            logger.debug('        breakdowns:')
            for breakdown in breakdowns:
                logger.debug('            {}'.format(breakdown))

        logger.debug('frames: {}'.format(frames))
        if not frames:
            warning_logger.warning(
                "attr '{}' has no frames data.".format(attr))
            return False

        offsetted_frames = [f + time_offset for f in frames]
        logger.debug('offsetted_frames: {}'.format(offsetted_frames))
        logger.debug('values: {}'.format(values))
        for frame, value in zip(offsetted_frames, values):
            breakdown = False
            if breakdowns:
                if frame in breakdowns:
                    breakdown = True

            maya.cmds.setKeyframe(
                item,
                attribute=attr,
                value=value,
                time=frame,
                breakdown=breakdown)

        for i in range(0, len(offsetted_frames)):
            logger.debug('i: {}'.format(i))
            frame = offsetted_frames[i]
            time = (frame, frame)
            logger.debug(
                'frame: {}'.format(frame))
            logger.debug(
                'time: {}'.format(time))

            keytangent_datum = {}

            for key, value in keytangent_data.iteritems():
                smart_value = ''
                if isinstance(value, list):
                    value_length = len(value)
                    logger.debug(
                        'value_length: {}'
                        .format(value_length))
                    logger.debug(
                        'i: {}'
                        .format(i))

                    if i > value_length - 1:
                        logger.debug(
                            'i ({}) clashes with value_length ({}). '
                            'Using last index instead'
                            .format(i, value_length))
                        smart_value = value[-1]
                    else:
                        logger.debug('value: {}'.format(value))
                        smart_value = value[i]
                else:
                    smart_value = value

                logger.debug(
                    "Getting value[{}] '{}' from key '{}' value '{}'"
                    .format(i, smart_value, key, value))
                keytangent_datum[str(key)] = smart_value

            logger.debug('keytangent_datum: {}'.format(keytangent_datum))

            if keytangent_datum:
                keytangent_datum.update({'time': time})
                maya.cmds.keyTangent(
                    item, **keytangent_datum)

        logger.debug(
            'infinity_data: {}'
            .format(infinity_data))

        # Apply infinity_data
        maya.cmds.setInfinity(
            item,
            preInfinite=str(preInfinite),
            postInfinite=str(postInfinite))
    return True


def set_default_tangent(tangent_mode, tangent_type):
    '''
    Sets the new tangent default mode for in tangent or out tangents on
    specified tangent_type
    '''
    logger = logging.getLogger('set_default_tangent')
    logger.setLevel(logging.DEBUG)

    if tangent_mode not in ('in', 'out'):
        logger.warning(
            'Unrecognized tangent mode "{}" (must be either "in" or "out").'
            .format(tangent_mode))
        return False

    settings = {'g': True}
    if tangent_mode == 'in':
        if tangent_type not in lib.IN_TAN_TYPES:
            logger.warning(
                'Unrecognized tangent_type "{}"'.format(tangent_type))
            return False
        settings['itt'] = tangent_type
    elif tangent_mode == 'out':
        if tangent_type not in lib.OUT_TAN_TYPES:
            logger.warning(
                'Unrecognized tangent_type "{}"'.format(tangent_type))
            return False
        settings['ott'] = tangent_type

    logger.debug(
        "Setting default '{}' tangent to type '{}'".format(
            tangent_mode, tangent_type))
    maya.cmds.keyTangent(**settings)
    return True


def get_anim_curves():
    # return maya.cmds.ls(
    #     typ=['animCurveTL', 'animCurveTU', 'animCurveTA', 'animCurveTT'])
    return maya.cmds.ls(typ=lib.ANIM_CURVE_TYPES)


def select_anim_curves():
    maya.cmds.select(get_anim_curves(), r=True)


def offset_anim_curve(anim_curve, offset):
    maya.cmds.keyframe(
        anim_curve, e=True, iub=True, r=True, o='move', tc=offset)


def offset_anim_curves(anim_curves, offset):
    maya.cmds.undoInfo(openChunk=True)
    try:
        for anim_curve in anim_curves:
            offset_anim_curve(anim_curve, offset)
    except Exception:
        traceback.print_exc()
    maya.cmds.undoInfo(closeChunk=True)

def get_item_anim_connections(item, attrs=[]):
    logger = logging.getLogger('get_item_anim_connections')
    logger.setLevel(logging.INFO)

    specified_amount = len(attrs)
    if not attrs:
        attrs = maya.cmds.listAttr(item, keyable=True)
    animated_attributes = []
    for attr in attrs:

        full_name_attr = '.'.join([item, attr])
        logger.debug('{}- {}'.format(SPACE, full_name_attr))

        if not maya.cmds.getAttr(full_name_attr, keyable=True):
            logger.warning(
                "{}attribute '{}' is not keyable and will be ignored.".format(
                    SPACE * 2, full_name_attr))
            continue
        connections = maya.cmds.listConnections(full_name_attr)
        logger.debug('{}connections: {}'.format(SPACE * 2, connections))
        if connections:
            for connection in connections:
                if maya.cmds.objectType(connection) in lib.ANIM_CURVE_TYPES:
                    logger.debug(
                        '{}Appending {} to animated_attributes...'.format(
                            SPACE * 3, full_name_attr))
                    animated_attributes.append(full_name_attr)

    plural = ''
    amount = 0
    if animated_attributes:
        amount = len(animated_attributes)
        if amount > 1:
            plural = 's'
        logger.info('animated_attributes:')
        for attribute in animated_attributes:
            logger.info('{}- {}'.format(SPACE, attribute))
    else:
        logger.info('animated_attributes: {}'.format(animated_attributes))
        amount = 'no'

    attrs_amount = ''
    if specified_amount:
        attrs_amount = '{} specified'.format(specified_amount)
    else:
        attrs_amount = '{} keyables'.format(len(attrs))
    logger.info(
        "item '{}' has {} animated attribute{} among {}.".format(
            item, amount, plural, attrs_amount))
    return animated_attributes
