import logging
import maya.cmds
import ast
import random
import traceback
from supa_python.generic_tools import list_tools

reload(list_tools)

# Attributes definitions ######################################################
XFORM_ATTRIBUTES = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']
RESET_ATTR_NAME = 'resetAttr'
MULTI_ATTRIBUTE_TYPES = ['double3', 'float3']
NON_RESETABLE_ATTRIBUTE_TYPES = list(MULTI_ATTRIBUTE_TYPES)
NON_RESETABLE_ATTRIBUTE_TYPES.append('string')

SPACE = ' ' * 4


def _init_logger(function_name):
    logger = logging.getLogger('.'.join([__name__, function_name]))
    logger.setLevel(logging.INFO)
    return logger


def add_attr(
        item, attr_type, ln, nn=None, dt=None, at=None, en=None,
        min_value=None, max_value=None, dv=None, parent=None, children=[]):
    # logger = _init_logger('add_attr')
    logger = logging.getLogger('add_attr')
    logger.setLevel(logging.INFO)
    print nn
    if '.' in ln:
        raise RuntimeError(
            "Attribute long name '{}' contains forbidden caracter '.'"
            .format(ln))

    default_axes = ['X', 'Y', 'Z']
    smart_types = [attr_type]
    smart_lns = [ln]
    smart_dvs = []
    smart_nns = []

    if nn:
        smart_nns = [nn]

    # Multi Attributes
    if attr_type in ('double3', 'float3'):
        # attr_type needs to change for children
        simple_type = 'double'
        if simple_type in attr_type:
            for i in range(3):
                smart_types.append(simple_type)

        # ln needs to change for children
        if not children:
            for axis in default_axes:
                smart_lns.append('{}{}'.format(ln, axis))
                if nn:
                    smart_nns.append('{}{}'.format(nn, axis))
        else:
            for child in children:
                smart_lns.append('{}{}'.format(ln, child))
                if nn:
                    smart_nns.append('{}{}'.format(nn, child))

        if len(smart_lns) != len(smart_types):
            raise RuntimeError(
                'Amounts of longs names ({}) and types ({}) do not match!'
                .format(len(smart_lns), len(smart_types)))

        # nn can change for children if initially required
        # if nn:
        #     print 'nn detected: {}'.format(nn)
        #     if not children:
        #         for axis in default_axes:
        #             smart_nns.append(
        #                 '{} {}'.format(nn.capitalize(), axis.capitalize()))
        #     raise RuntimeError('not implemented yet.')

        #     if len(smart_nns) != len(smart_types):
        #         raise RuntimeError(
        #             'Amounts of nice names ({}) and types ({}) do not match!'
        #             .format(len(smart_nns), len(smart_types)))
        if dv:
            if type(dv) == list:
                dv_amount = len(dv)
                if dv_amount != 3 and dv_amount != 1:
                    raise RuntimeError(
                        'Length of default values should be either 1 or 3 '
                        'instead of {} match!'
                        .format(dv_amount))
                for value in dv:
                    smart_dvs.append(value)
            if type(dv) == float:
                smart_dvs = [dv] * 3
    # elif attr_type in ('double'):
    #     if type(dv) == float:
    #         smart_dvs[0] = dv

    # Define new attributes arguments list
    attrs_args = []
    smart_parent = parent
    n = 0
    for smart_type, smart_ln in zip(smart_types, smart_lns):
        args = {
            'ln': smart_ln,
            'keyable': True,
        }

        if smart_nns:
            args['nn'] = smart_nns[n]

        lock = False
        if smart_type in ('bool', 'long', 'enum', 'double', 'double3'):
            args['at'] = smart_type
            if smart_parent:
                args['p'] = smart_parent

            if min_value is not None:
                args['min'] = min_value
            if max_value is not None:
                args['max'] = max_value
            if dv is not None:
                args['dv'] = dv

            if smart_type in ('double3', 'float3'):
                smart_parent = smart_ln
            else:
                if smart_dvs:
                    args['dv'] = smart_dvs[n]
                if smart_type == 'enum':
                    args['en'] = en
                # elif smart_type == 'compound':
                #     args['multi'] = True
                #     args['nc'] = 3

        elif smart_type in ('string', ):
            args['dt'] = smart_type
        elif smart_type == 'separator':
            args['at'] = 'enum'
            args['en'] = ' '
            lock = True
        else:
            logger.error("Unrecognized smart_type '{}'.".format(smart_type))
            return None

        # if dv and smart_type not in ('string', ):
        #     args['dv'] = dv

        # Print args
        for key, value in args.iteritems():
            logger.debug('    {}: {}'.format(key, value))

        attrs_args.append(args)
        n += 1

    # Create all Attributes in a row (because of maya API)
    for args in attrs_args:
        logger.info('maya.cmds.addAttr({}, {})'.format(item, args))
        maya.cmds.addAttr(item, **args)

    # Check atrbiutes and list them all
    new_attrs = []
    for args in attrs_args:
        ln = args.get('ln')
        new_attr = '.'.join((item, ln))

        if not maya.cmds.objExists(new_attr):
            logger.warning('Could not create attribute {}'.format(new_attr))
            return None

        new_attrs.append(new_attr)

        # Lock State
        if lock:
            maya.cmds.setAttr(new_attr, lock=True)
        if smart_dvs:
            if smart_type in ('string', ):
                maya.cmds.setAttr(new_attr, dv, type=smart_type)
            else:
                logger.debug('setAttr({}, {})'.format(new_attr, dv))
                maya.cmds.setAttr(new_attr, dv)
    if not new_attrs:
        logger.error('No attribute were created.')
        return []

    # Compute output to be either a single string if only one attribute has
    # been added, ar a list, in case of double3, float3, multi, etc...
    plural = ''
    output = None
    if len(new_attrs) > 1:
        plural = 's'
        output = list(new_attrs)
    else:
        output = new_attrs[0]

    logger.debug('Succesfully Added attribute{} {}'.format(plural, output))
    return output


def get_item_attrs(item, ignore_parents_for_multi=False):
    '''
    Returns a list of given item's attributes
    Note: if optionnal 'ignore_parents_for_multi' argument is set to True,
    the returned list will never contain the multi attributes parent name
    (only it's children)
    '''
    logger = _init_logger('get_item_attrs')
    logger.debug("item: {}".format(item))

    if maya.cmds.objExists(item) == 0:
        raise NameError("given item '{}' doesn't exist".format(item))
    raw_item_attrs = maya.cmds.listAttr(item, ud=True, m=False, v=True)

    if not raw_item_attrs:
        return []
    item_attrs = []
    if ignore_parents_for_multi:
        for raw_item_attr in raw_item_attrs:
            full_name = '.'.join([item, raw_item_attr])
            parent_attr = maya.cmds.addAttr(full_name, q=True, parent=True)
            if raw_item_attr != parent_attr:
                item_attrs.append(raw_item_attr)
    else:
        item_attrs = list(raw_item_attrs)

    if item_attrs:
        logger.debug("item_attrs ({}):".format(len(item_attrs)))
        for item_attr in item_attrs:
            logger.debug(item_attr)

    return item_attrs


def copy_attributes(source_item, destination_item, copy_value=False):
    '''
    Function that copies attributes from source_item to destination_item
    (and copies the value as well if argument is provided as 'True')
    '''
    logger = _init_logger('copy_attributes')
    if maya.cmds.objExists(source_item) == 0:
        raise NameError(
            "source_item '{}' doesn't exist.".format(source_item)
        )

    if maya.cmds.objExists(destination_item) == 0:
        return
        raise NameError(
            "destination_item '{}' doesn't exist.".format(destination_item)
        )

    # source_attrs = maya.cmds.listAttr(source_item, ud=True, m=False)
    source_attrs = get_item_attrs(source_item)
    if not source_attrs:
        msg = 'No source_attrs found from source_item {}.'.format(source_item)
        logger.error(msg)
        raise RuntimeError(msg)

    for source_attr in source_attrs:
        logger.debug("")
        logger.debug("source_attr: {}".format(source_attr))

        source_attr_full = '.'.join([source_item, source_attr])
        # Attr Type
        logger.debug("Querying attribute type...")
        attr_type = maya.cmds.getAttr(source_attr_full, typ=True)
        logger.debug("attr_type: {}".format(attr_type))

        # Attr Value
        logger.debug("Querying attribute value...")
        tmp_value = maya.cmds.getAttr(source_attr_full)
        value = tmp_value
        if attr_type in MULTI_ATTRIBUTE_TYPES:
            if isinstance(tmp_value, list):
                value = tuple(tmp_value[0])
        logger.debug("value: {}".format(value))

        # Attr Default Value
        logger.debug("Querying default value...")
        default_value = maya.cmds.addAttr(source_attr_full, q=True, dv=True)
        logger.debug("default_value: {}".format(default_value))

        # Attr Parent
        logger.debug("Querying parent...")
        parent = maya.cmds.addAttr(source_attr_full, q=True, p=True)
        logger.debug("parent: {}".format(parent))

        logger.debug("Adding:")
        logger.debug("attribute name: {}".format(source_attr))
        logger.debug("type: {}".format(attr_type))
        logger.debug("on item: {}".format(destination_item))

        if parent == source_attr:
            if attr_type != 'string':
                maya.cmds.addAttr(
                    destination_item,
                    ln=source_attr,
                    at=attr_type,
                )

                if attr_type in MULTI_ATTRIBUTE_TYPES:
                    logger.debug(
                        "[!] : source_attr_full '{}' is a multi attribute."
                        " Querying children...".format(source_attr_full)
                    )
                    source_sub_attrs = maya.cmds.listAttr(
                        source_attr_full,
                        m=True
                    )
                    if source_sub_attrs[0] == source_attr:
                        source_sub_attrs.pop(0)

                    for source_sub_attr in source_sub_attrs:
                        source_sub_attr_full = (
                            '{}.{}'
                            .format(source_item, source_sub_attr)
                        )

                        # Sub Attr Type
                        logger.debug("Querying sub attribute type...")
                        sub_attr_type = maya.cmds.getAttr(
                            source_sub_attr_full, typ=True
                        )
                        logger.debug("sub_attr_type: {}".format(sub_attr_type))

                        logger.debug("Adding:")
                        logger.debug(
                            "attribute name: {}".format(source_sub_attr)
                        )
                        logger.debug("type: {}".format(sub_attr_type))
                        logger.debug("on item: {}".format(destination_item))

                        logger.debug("with parent: {}".format(source_attr))

                        maya.cmds.addAttr(
                            destination_item,
                            ln=source_sub_attr,
                            at=sub_attr_type,
                            p=source_attr
                        )

                        # maya.cmds.addAttr(
                        #     longName='bess',
                        #     attributeType='double', parent='sanders'
                        # )
                        # maya.cmds.addAttr(
                        #     longName='les',
                        #     attributeType='double', parent='sanders'
                        # )
                        # maya.cmds.addAttr( longName='wes',
                        #     attributeType='double', parent='sanders'
                        # )

            elif attr_type == 'string':
                maya.cmds.addAttr(
                    destination_item,
                    ln=source_attr,
                    dt=attr_type
                )

        destination_attr_full = '.'.join([destination_item, source_attr])
        if maya.cmds.objExists(destination_attr_full):
            logger.debug(
                "Added new destination_attr_full: {}"
                .format(destination_attr_full))
            maya.cmds.setAttr(
                destination_attr_full,
                cb=True
            )
            maya.cmds.setAttr(
                destination_attr_full,
                k=True
            )

            if copy_value:
                logger.debug(
                    "Copying value {} on attr of type '{}'..."
                    .format(value, attr_type))
                if attr_type in ('string'):
                    maya.cmds.setAttr(
                        destination_attr_full,
                        value,
                        type='string')
                elif attr_type in MULTI_ATTRIBUTE_TYPES:
                    maya.cmds.setAttr(
                        destination_attr_full,
                        value[0],
                        value[1],
                        value[2])
                else:
                    maya.cmds.setAttr(
                        destination_attr_full,
                        value)

    destination_attrs = get_item_attrs(destination_item)
    list_tools.compare_attribute_lists(source_attrs, destination_attrs)


def get_matching_items(list1, list2):
    '''
    Function that returns a list containing only existing items in both lists
    in the same order as list1
    '''
    logger = _init_logger('get_matching_items')
    logger.setLevel(logging.INFO)
    if not list1:
        raise NameError("list1 is empty")

    if not list2:
        raise NameError("list2 is empty")

    similar_list = []
    if list1 and list2:
        for item in list1:
            logger.debug('{}item: {}'.format('   ' * 3, item))
            if item in list2:
                logger.debug('{}is in both lists!'.format('   ' * 4))
                similar_list.append(item)
        logger.debug('similar_list: {}'.format(similar_list))

    return similar_list


def get_mismatching_items(list1, list2):
    '''
    Function that returns two lists containing only mismatching items
    between two lists
    '''
    if not list1:
        raise NameError("list1 is empty")

    if not list2:
        raise NameError("list2 is empty")

    logger = _init_logger('get_mismatching_items')

    if list1 and list2:
        mismatching_list1 = []
        for item in list1:
            if item not in list2:
                mismatching_list1.append(item)
        logger.debug('mismatching_list1', mismatching_list1)

        mismatching_list2 = []
        for item in list2:
            if item not in list1:
                mismatching_list2.append(item)
        logger.debug('mismatching_list2', mismatching_list2)

        return mismatching_list1, mismatching_list2


def get_alt_items(mismatching_list1, mismatching_list2, search, replace):
    '''
    Function that returns a list containing only matching items
    to mismatching_list1 from mismatching_list2 after search and replace
    '''
    logger = _init_logger('get_alt_items')
    logger.setLevel(logging.INFO)
    logger.debug('mismatching_list1: {}'.format(mismatching_list1))
    logger.debug('mismatching_list2: {}'.format(mismatching_list2))
    logger.debug('search: {}'.format(search))
    logger.debug('replace: {}'.format(replace))

    if not mismatching_list1:
        raise NameError("mismatching_list1 is empty")

    if not mismatching_list2:
        raise NameError("mismatching_list2 is empty")

    if mismatching_list1 and mismatching_list2:
        logger.debug('mismatching_list1', mismatching_list1)
        logger.debug('mismatching_list2', mismatching_list2)

        alt_items1 = []
        alt_items2 = []
        for item in mismatching_list1:
            logger.debug("item: '{}'...".format(item))
            if item in mismatching_list2:
                raise NameError(
                    "item {} from mismatching_list1 already matches "
                    "an item from mismatching_list2."
                    .format(item)
                )
            else:
                found = 0
                for src, rplc in zip(search, replace):
                    if found == 0:
                        alt_item = item.replace(src, rplc)
                        logger.debug(
                            "Checking if alt_item '{}' exists..."
                            .format(alt_item))
                        if alt_item in mismatching_list2:
                            found = 1
                            logger.debug("Found: '{}' ".format(alt_item))
                            alt_items1.append(item)
                            alt_items2.append(alt_item)
                        else:
                            logger.debug('No')

        logger.debug('alt_items1', alt_items1)
        logger.debug('alt_items2', alt_items2)

        logger.info(
            'After mismatching list, only following attribute couples can be '
            'identified:')
        for alt_item1, alt_item2 in zip(alt_items1, alt_items2):
            logger.info('    {}  <->  {}'.format(alt_item1, alt_item2))
        return alt_items1, alt_items2


def split_attr(attr):
    '''
    Returns a list containing single children attributes from any given attr
    example: xxx.rotate --> [xxx.rotateX, xxx.rotateY, xxx.rotateZ]
    '''
    logger = logging.getLogger('split_attr')
    logger.setLevel(logging.INFO)
    logger.debug('attr: {}'.format(attr))

    elementary_attrs = []
    object_name = attr.split('.')[0]
    attr_type = maya.cmds.getAttr(attr, type=True)
    if attr_type in MULTI_ATTRIBUTE_TYPES:
        children_attrs = maya.cmds.listAttr(attr, c=True)[1:]
        # logger.debug('children_attrs:')
        for c_attr in children_attrs:
            # logger.debug('    - {}'.format(c_attr))
            e_attr = '{}.{}'.format(object_name, c_attr)
            # logger.debug('e_attr: {}'.format(e_attr))
            elementary_attrs.append(e_attr)
    else:
        elementary_attrs.append(attr)
    logger.debug('elementary_attrs:')
    for e_attr in elementary_attrs:
        logger.debug('    - {}'.format(e_attr))
    return elementary_attrs


def treat_attributes(source_attrs, dest_attrs, action, force=False):
    logger = _init_logger('connect_attributes')
    logger.setLevel(logging.INFO)
    if not source_attrs:
        logger.debug("sources_attrs is empty.")
    if not dest_attrs:
        logger.debug("dest_attrs is empty.")

    for source_attr, dest_attr in zip(source_attrs, dest_attrs):
        logger.debug("source_attr '{}'".format(source_attr))
        logger.debug("dest_attr '{}'".format(dest_attr))
        logger.debug(
            "Checking if both attributes exist '{}' -> '{}'"
            .format(source_attr, dest_attr))
        if maya.cmds.objExists(source_attr) and maya.cmds.objExists(dest_attr):
            if action == 'connect':
                logger.debug(
                    "Connecting '{}' -> '{}'".format(source_attr, dest_attr))
                source_split_attr = split_attr(source_attr)
                dest_split_attr = split_attr(dest_attr)
                if len(source_split_attr) != len(dest_split_attr):
                    raise IndexError(
                        'Different amounts of elementary attrs have been found'
                        ' for source ({}) and destination ({}) attrs!'
                        .format(source_attr, dest_attr))
                for src_at, dest_at in zip(source_split_attr, dest_split_attr):
                    maya.cmds.connectAttr(src_at, dest_at, force=force)
            elif action == 'update':
                value = maya.cmds.getAttr(source_attr)

                locked = maya.cmds.getAttr(dest_attr, lock=True)
                if locked and force:
                    logger.debug(
                        "{}dest_attr '{}' is Locked."
                        .format(' ' * 5 * 4, dest_attr))
                    if force:
                        logger.debug(
                            "{}Unlocking '{}'..."
                            .format(' ' * 6 * 4, dest_attr))
                        maya.cmds.setAttr(dest_attr, lock=False)
                        logger.debug(
                            "{}Updating '{}' -> '{}'"
                            .format(' ' * 6 * 4, source_attr, dest_attr))
                        maya.cmds.setAttr(dest_attr, value)
                        logger.debug(
                            "{}Relocking '{}'..."
                            .format(' ' * 6 * 4, dest_attr))
                        maya.cmds.setAttr(dest_attr, lock=True)

                if not locked:
                    logger.debug(
                        "Updating '{}' -> '{}'".format(source_attr, dest_attr))
                    maya.cmds.setAttr(dest_attr, value)
            else:
                logger.error(
                    "Unrecognized action '{}'.".format(action))


def connect_attributes(source_attrs, dest_attrs, force=False):
    treat_attributes(source_attrs, dest_attrs, 'connect', force=force)


def update_attributes(source_attrs, dest_attrs):
    treat_attributes(source_attrs, dest_attrs, 'update')


def treat_similar_attributes(
        source_item,
        destination_item,
        action,
        search=(''),
        replace=('')):
    logger = _init_logger('treat_similar_attributes')
    logger.setLevel(logging.INFO)

    logger.debug('source_item: {}'.format(source_item))
    logger.debug('destination_item: {}'.format(destination_item))

    # source_attributes
    source_attributes = get_item_attrs(
        source_item, ignore_parents_for_multi=True)
    logger.debug('source_attributes: {}'.format(source_attributes))

    destination_attributes = get_item_attrs(destination_item)
    logger.debug('destination_attributes: {}'.format(destination_attributes))

    # matching_attributes
    logger.debug('Looking for matching_attributes...')
    matching_attributes = get_matching_items(
        source_attributes, destination_attributes
    )
    logger.debug("matching_attributes: '{}'".format(matching_attributes))

    # mismatching_attributes
    logger.debug('Looking for mismatching_attributes...')
    mismatching_attributes1, missmatching_attributes2 = get_mismatching_items(
        source_attributes, destination_attributes
    )
    logger.debug(
        "mismatching_attributes1: '{}'".format(mismatching_attributes1))
    logger.debug(
        "missmatching_attributes2: '{}'".format(missmatching_attributes2))

    source_attributes = list(matching_attributes)
    destination_attributes = list(matching_attributes)

    if mismatching_attributes1 and missmatching_attributes2:
        # alt_attributes
        alt_attributes1, alt_attributes2 = get_alt_items(
            mismatching_attributes1,
            missmatching_attributes2,
            search,
            replace
        )
        logger.debug('alt_attributes1: {}'.format(alt_attributes1))
        logger.debug('alt_attributes2: {}'.format(alt_attributes2))

        # source_attributes
        source_attributes.extend(alt_attributes1)

        # destination_attributes
        destination_attributes.extend(alt_attributes2)

    logger.debug('source_attributes: {}'.format(source_attributes))
    logger.debug('destination_attributes: {}'.format(destination_attributes))

    # raise NameError("tmp Debug.")

    if len(source_attributes) != len(destination_attributes):
        raise IndexError(
            "source_attributes ({}) and destination_attributes ({})"
            "have different lengths"
            .format(len(source_attributes), len(destination_attributes))
        )

    if action == 'connect':
        # connect_attributes
        connect_attributes(
            [source_item + '.' + attr for attr in source_attributes],
            [destination_item + '.' + attr for attr in destination_attributes]
        )
    elif action == 'update':
        update_attributes(
            [source_item + '.' + attr for attr in source_attributes],
            [destination_item + '.' + attr for attr in destination_attributes]
        )


def connect_similar_attributes(
    source_item,
    destination_item,
    search=(''),
    replace=('')
):
    treat_similar_attributes(
        source_item,
        destination_item,
        'connect',
        search=search,
        replace=replace)


def update_similar_attributes(
        source_item,
        destination_item,
        search=(''),
        replace=('')):
    treat_similar_attributes(
        source_item,
        destination_item,
        'update',
        search=search,
        replace=replace)


def lock_attributes(attributes, lock=True, keyable=False, channelBox=True):
    logger = _init_logger('lock_attributes')
    if not attributes:
        raise NameError("No attribute given.")
    for attribute in attributes:
        if maya.cmds.objExists(attribute) == 0:
            raise NameError("attribute {} doesn't exist".format(attribute))

        logger.debug(
            "Locking attribute '{}' (lock={}, keyable={}, channelBox={})"
            .format(attribute, lock, keyable, channelBox))
        maya.cmds.setAttr(
            attribute, lock=lock, keyable=keyable, channelBox=channelBox)


def get_attr_variations(item=None, attr=None, time_range=None, time_step=1):
    '''
    function that returns the variation on an attribute's value over time_range
    by time_step (which is set to 1 by default)
    '''

    logger = logging.getLogger('|')

    if not time_range:
        logger.warning('Need to specify a time_range.')
        return None

    if not time_step:
        logger.warning('Need to specify a time_step.')
        return None

    if not item:
        logger.warning('Need to specify an item.')
        return None

    if not attr:
        logger.warning('Need to specify an attr.')
        return None

    attribute = '.'.join([item, attr])
    if not maya.cmds.objExists(attribute):
        logger.warning('attribute {} does not exist'.format(attribute))
        return None

    logger = _init_logger('get_attr_variations')

    min_time = time_range[0]
    max_time = time_range[1]

    scaled_min_time = int(min_time * 100)
    scaled_max_time = int(max_time * 100)

    attr_values = []
    for scaled_time in range(scaled_min_time, scaled_max_time):
        logger.debug('scaled_time: {}'.format(scaled_time))
        time = float(scaled_time) / 100
        logger.debug('time: {}'.format(time))
        attr_values.append(maya.cmds.getAttr(attribute, time=time))

    max_value = max(attr_values)
    min_value = min(attr_values)
    variation_delta = max_value - min_value

    print(
        "within the time range {} - {}, attribute {} hax a max variation of {}"
        .format(min_time, max_time, attribute, variation_delta))

    return variation_delta


def get_stored_reset_attr_data(item):
    logger = _init_logger('get_stored_reset_attr_data')
    logger.debug('Getting stored_reset_attr_data...')
    logger.debug('RESET_ATTR_NAME: {}'.format(RESET_ATTR_NAME))
    reset_data_attr = '.'.join([item, RESET_ATTR_NAME])
    stored_reset_attr_data = None
    if maya.cmds.objExists(reset_data_attr):
        stored_reset_attr_data = ast.literal_eval(
            maya.cmds.getAttr(reset_data_attr))
    logger.debug('stored_reset_attr_data: {}'.format(stored_reset_attr_data))
    return stored_reset_attr_data


def get_reset_attr_data(item):
    logger = _init_logger('get_reset_attr_data')
    logger.debug('Getting reset_attr_data...')
    reset_attr_data = {}
    attrs = get_item_attrs(item)
    if not attrs:
        return reset_attr_data
    if RESET_ATTR_NAME in attrs:
        attrs.remove(RESET_ATTR_NAME)
    for attr in attrs:
        logger.info(attr)
        attr_type = maya.cmds.getAttr('.'.join([item, attr]), type=True)
        logger.info('    {}'.format(attr_type))
        if attr_type not in NON_RESETABLE_ATTRIBUTE_TYPES:
            reset_attr_data[attr] = maya.cmds.getAttr('.'.join([item, attr]))
    return reset_attr_data


def store_reset_attr_data(item):
    logger = _init_logger('set_reset_attr_data')
    logger.debug('Setting reset_attr_data...')
    if not maya.cmds.objExists(item):
        logger.warning("item: {} doesn't exist.".format(item))
        return False
    # Get reset data dictionnary
    reset_attr_data = get_reset_attr_data(item)
    if not reset_attr_data:
        logger.warning(
            "No reset_attr_data could be found for item: {}."
            .format(item))
        return False
    # Convert it as a string
    str_reset_attr_data = str(reset_attr_data)
    reset_data_attr = '.'.join([item, RESET_ATTR_NAME])
    if not maya.cmds.objExists(reset_data_attr):
        logger.info(
            "Item '{}' has no {} attribute yet. Creating it..."
            .format(item, RESET_ATTR_NAME))
        maya.cmds.addAttr(item, ln=RESET_ATTR_NAME, dt='string')
        maya.cmds.setAttr(reset_data_attr, lock=False)

    locked = maya.cmds.getAttr(reset_data_attr, lock=True)
    if locked:
        logger.info(
            "reset_data_attr '{}' is locked. Unlocking it to update it..."
            .format(reset_data_attr))
        maya.cmds.setAttr(reset_data_attr, lock=False)
    # Set reset_data_attr's value to str_reset_attr_data
    maya.cmds.setAttr(reset_data_attr, str_reset_attr_data, type='string')
    if locked:
        logger.info(
            "Re-locking reset_data_attr '{}'..."
            .format(reset_data_attr))
        maya.cmds.setAttr(reset_data_attr, lock=True)
    logger.info("Successfully stored reset data.")
    return True


def apply_reset_attr_data(item, attr_filter=(False, False, False)):
    logger = _init_logger('apply_reset_attr')
    logger.setLevel(logging.INFO)

    logger.info('item: {}'.format(item))

    # Filtering
    attrs_long_name = []
    attrs_short_name = []
    if attr_filter:
        translates, rotates, scales = attr_filter
        if translates:
            attrs_long_name.append('translate')
            attrs_short_name.append('t')
        if rotates:
            attrs_long_name.append('rotate')
            attrs_short_name.append('r')
        if scales:
            attrs_long_name.append('scale')
            attrs_short_name.append('s')
    logger.debug('attrs_long_name: {}...'.format(attrs_long_name))
    logger.debug('attrs_short_name: {}...'.format(attrs_short_name))

    filtered_attrs = []
    for long_name_attr, short_name_attr in \
            zip(attrs_long_name, attrs_short_name):
        for axis in ('x', 'y', 'z'):
            filtered_attrs.append('{}{}'.format(short_name_attr, axis))
            filtered_attrs.append(
                '{}{}'.format(long_name_attr, axis.capitalize()))
    logger.debug('filtered_attrs: {}...'.format(filtered_attrs))

    reset_attr_data = get_stored_reset_attr_data(item)
    if reset_attr_data:
        for attr, value in reset_attr_data.iteritems():
            logger.debug('attr: {}...'.format(attr))
            locked = maya.cmds.getAttr('.'.join([item, attr]), lock=True)
            if not locked:
                if filtered_attrs:
                    if attr in filtered_attrs:
                        logger.debug('Attr is in filtered_attrs...')
                        logger.debug(
                            'Setting value {} on attr {}...'
                            .format(attr, value))
                        maya.cmds.setAttr('.'.join([item, attr]), value)
                else:
                    logger.debug(
                        'Setting value {} on attr {}...'.format(attr, value))
                    maya.cmds.setAttr('.'.join([item, attr]), value)


def set_default_value(attribute, new_value):
    if not maya.cmds.objExists(attribute):
        raise NameError("attribute '{}' doesn't exist.")
    maya.cmds.addAttr(attribute, e=True, dv=new_value)
    return True


def randomize_selection(
        tx=None, ty=None, tz=None,
        rx=None, ry=None, rz=None,
        sx=None, sy=None, sz=None):
    '''
    Function that applyies randoms values on queried transform attributes
    All are off by default
    '''
    items = maya.cmds.ls(sl=True, type='transform')
    maya.cmds.select(clear=True)
    print items

    for item in items:
        translates = maya.cmds.xform(item, ws=True, q=True, t=True)
        rotates = maya.cmds.xform(item, ws=True, q=True, ro=True)
        scales = maya.cmds.xform(item, ws=True, q=True, s=True)

        if tx:
            translates[0] = random.randrange(tx)
        if ty:
            translates[1] = random.randrange(ty)
        if tz:
            translates[2] = random.randrange(tz)
        if rx:
            rotates[0] = random.randrange(rx)
        if ry:
            rotates[1] = random.randrange(ry)
        if rz:
            rotates[2] = random.randrange(rz)
        if sx:
            scales[0] = random.randrange(sx)
        if sy:
            scales[0] = random.randrange(sy)
        if sz:
            scales[0] = random.randrange(sz)

        print("Applying translates {} to item {}").format(translates, item)
        print("Applying rotates {} to item {}").format(rotates, item)
        print("Applying scales {} to item {}").format(scales, item)

        maya.cmds.xform(item, ws=True, t=translates)
        maya.cmds.xform(item, ws=True, ro=rotates)
        maya.cmds.xform(item, ws=True, s=scales)


def reverse_attributes(attribute1, attribute2):
    '''
    Function that reverts attribute1 with attribute2 such as:
            attribute2 = 1-attribute1
    '''

    attributes = [attribute1, attribute2]
    for input_attribute in attributes:
        if not maya.cmds.objExists(input_attribute):
            print(
                "Error: Given attribute ({}) doesn't exist"
                .format(input_attribute))
            return

    base_name = attribute1.split('.', 2)[1]

    reverse = maya.cmds.createNode(
        'reverse', name='{}_reverse'.format(base_name))

    maya.cmds.connectAttr(attribute1, '{}.inputX'.format(reverse))
    maya.cmds.connectAttr('{}.outputX'.format(reverse), attribute2)


def add_resetAttribut(listObj=[]):

    logger = logging.getLogger('|')

    if not listObj:
        listObj = maya.cmds.ls(sl=True)

    for obj in listObj:
        logger.debug('{}Object: {}'.format(SPACE * 3, obj))

        # List all keyable attributs
        logger.debug('{}List all keyable attributes...'.format(SPACE * 3))
        all_attr = maya.cmds.listAttr(obj, k=True, u=True, se=True)
        if all_attr:
            for attr in all_attr:
                logger.debug('{}{}'.format(SPACE * 5, attr))

            # Remove attribut in use and vector attributs
            logger.debug(
                '{}Looking for attributes to ignore...'.format(SPACE * 4))
            valid_attrs = []
            ignored_types = ['double3', 'string', 'float3']
            for attribut in all_attr:
                try:
                    # get attribut's input connections
                    input_connections = maya.cmds.listConnections(
                        (obj + '.' + attribut),
                        d=False,
                        s=True
                    )
                    connections_amount = 0
                    if input_connections:
                        connections_amount = len(input_connections)
                    # get attribute's type
                    typeAt = maya.cmds.getAttr(
                        (obj + '.' + attribut),
                        type=True
                    )

                    logger.debug(
                        '{}Attribute: {} (type: {}) (connections: {})'
                        .format(
                            SPACE * 6, attribut, typeAt,
                            connections_amount)
                    )
                    if input_connections:
                        logger.debug(
                            '{}has input connections and will be ignored'
                            .format(SPACE * 7, attribut)
                        )
                    if typeAt in ignored_types:
                        logger.debug(
                            '{}is a {} attribute and will be ignored'
                            .format(SPACE * 7, attribut, typeAt)
                        )

                    if input_connections or typeAt in ignored_types:
                        logger.debug(
                            '{}Ignoring {}.'.format(SPACE * 7, attribut)
                        )
                    else:
                        logger.debug(
                            '{}is a valid attribute.'
                            .format(SPACE * 7, attribut)
                        )
                        valid_attrs.append(attribut)
                except Exception:
                    traceback.print_exc()

            if not valid_attrs:
                logger.debug(
                    '{}No valid attribute could be found on {}.'
                    .format(SPACE * 5, obj)
                )
                return

            logger.debug(
                '{}List of valid attributes of {}...'
                .format(SPACE * 4, obj)
            )
            for valid_attr in valid_attrs:
                logger.debug('{}'.format(SPACE * 5, valid_attr))

            # Create dictionnary
            logger.debug('{}Creating dictionnary...'.format(SPACE * 4))
            d_attr = {}
            for attr in valid_attrs:
                logger.debug('{}attr: {}'.format(SPACE * 5, attr))

                full_attr_name = '{}.{}'.format(obj, attr)
                logger.debug(
                    '{}full_attr_name: {}'
                    .format(SPACE * 5, full_attr_name))

                value_rst = round(maya.cmds.getAttr(full_attr_name), 4)
                d_attr[attr] = value_rst

            rstAt_val = str(d_attr)

            # Create or update 'resetAttr'
            if maya.cmds.objExists(obj + '.resetAttr'):
                maya.cmds.setAttr((obj + '.resetAttr'), lock=False)
                maya.cmds.setAttr(
                    (obj + '.resetAttr'),
                    rstAt_val, lock=True, type='string'
                )
                logger.debug(
                    '{}Reset value updated on: {}'.format(SPACE * 5, obj)
                )
            else:
                maya.cmds.addAttr(obj, ln='resetAttr', dt='string')
                maya.cmds.setAttr(
                    (obj + '.resetAttr'), rstAt_val,
                    lock=True, type='string'
                )
                logger.debug(
                    '{}Reset attribut created on: {}'
                    .format(SPACE * 5, obj)
                )


def apply_resetAttribut(listObj=[]):
    logger = logging.getLogger()
    if not listObj:
        listObj = maya.cmds.ls(sl=True)

    listZero = [
        'translateX', 'translateY', 'translateZ',
        'rotateX', 'rotateY', 'rotateZ'
    ]
    listOne = [
        'scaleX', 'scaleY', 'scaleZ', 'visibility'
    ]

    for anim in listObj:
        if maya.cmds.objExists(anim + '.resetAttr'):
            toto = maya.cmds.getAttr((anim + '.resetAttr'), asString=True)
            d_attr = eval(toto)

            for i, e in enumerate(d_attr.keys()):
                attr = [d_attr.keys()[i]]
                ctrl_attr = anim + '.' + ''.join(attr)
                value = d_attr[e]

                if maya.cmds.objExists(ctrl_attr):
                    lockVal = maya.cmds.getAttr(ctrl_attr, lock=True)
                    if not lockVal:
                        try:
                            maya.cmds.setAttr(ctrl_attr, value)
                        except Exception:
                            logger.debug(
                                '{}Could not set attribut: {}'
                                .format(SPACE * 8, ctrl_attr)
                            )
        else:
            attrs = maya.cmds.listAttr(anim, u=True, k=True)
            for at in attrs:
                if 'jointOrient' not in at and 'rotateOrder' not in at:
                    animAt = anim + '.' + at
                    lockVal = maya.cmds.getAttr(animAt, lock=True)
                    listCo = maya.cmds.listConnections(animAt, d=0, s=1)
                    typeAt = maya.cmds.getAttr(animAt, type=True)

                    if typeAt in ('double3', 'float3', 'string'):
                        print(
                            "ignoring at '{}' because of type '{}'..."
                            .format(at, typeAt))
                        pass
                    else:
                        if not listCo and not lockVal:
                            if at in listZero:
                                maya.cmds.setAttr(animAt, 0)
                            elif at in listOne:
                                maya.cmds.setAttr(animAt, 1)
                            else:
                                dv = maya.cmds.addAttr(
                                    animAt, q=True, dv=True
                                )
                                maya.cmds.setAttr(animAt, dv)


def check_anim_controllers_list(anim_controllers=[]):
    logger = logging.getLogger()

    # Check given anim_controllers' list
    if not anim_controllers:
        logger.debug(
            "{}Error: No anim controller was provided.".format(SPACE * 2))
        return 0

    for anim_controller in anim_controllers:
        logger.debug('{}{}'.format(SPACE * 2, anim_controller))

    return 1


def store_default_values(anim_controllers=[]):
    logger = logging.getLogger()

    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    logger.debug("{}Storing Every Attribute's Default Value...".format(SPACE))

    logger.debug('{}anim_controllers: {}'.format(SPACE, anim_controllers))
    add_resetAttribut(listObj=anim_controllers)
    logger.debug("{}Done.".format(SPACE))


def restore_default_values(anim_controllers):
    logger = logging.getLogger()

    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    logger.debug(
        "{}Restoring Every Attribute's Default Value...".format(SPACE))

    logger.debug('{}anim_controllers: {}'.format(SPACE, anim_controllers))
    apply_resetAttribut(listObj=anim_controllers)
    logger.debug("{}Done.".format(SPACE * 1))


def update_vray_attr(item, value):
    # Patch msh_grp
    msh_grp = 'msh_grp'
    attr = 'vrayUserAttributes'
    vray_user_attr = '{}.{}'.format(msh_grp, attr)
    if not maya.cmds.objExists(vray_user_attr):
        vray_user_attr = add_attr(item, 'string', attr)

    # Update
    maya.cmds.setAttr(vray_user_attr, '{}=sel'.format(value), type='string')


def show_item_joint_orient(item, keyable=True):
    for axis in 'xyz':
        maya.cmds.setAttr('{}.jo{}'.format(item, axis), k=keyable)


def show_items_joint_orient(items, keyable=True):
    maya.cmds.undoInfo(openChunk=True)
    for item in items:
        show_item_joint_orient(item, keyable=keyable)
    maya.cmds.undoInfo(closeChunk=True)
