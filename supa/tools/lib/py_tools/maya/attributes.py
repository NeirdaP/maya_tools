import traceback
import logging
import maya.cmds
import ast
import random
from . import lib
from supa.tools.lib.py_tools import list_tools

# reload(lib)
# reload(list_tools)

# Attributes definitions ######################################################
SPACE = ' ' * 4


def add_attr(
        item, attr_type, ln, nn=None, dt=None, at=None, en=None,
        min_value=None, max_value=None, dv=None, parent=None, children=[]):
    logging.debug('attr_type: {}'.format(attr_type))
    logging.debug('nn: {}'.format(nn))
    logging.info('dv: {}'.format(dv))
    # logging.debug('nn: {}'.format(nn))

    if '.' in ln:
        raise RuntimeError(
            "Attribute long name '{}' contains forbidden caracter '.'"
            .format(ln))

    smart_types = [attr_type]
    smart_lns = [ln.split('|')[-1]]
    smart_dvs = []
    smart_nns = []

    if nn:
        smart_nns = [nn]

    # Multi Attributes
    if attr_type in lib.MULTI_ATTRIBUTE_TYPES:
        # attr_type needs to change for children
        simple_type = 'double'
        if simple_type in attr_type:
            for i in range(3):
                smart_types.append(simple_type)

        # ln needs to change for children
        if not children:
            for axis in lib.AXES:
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
    elif attr_type in ('double'):
        if dv is not None:
            logging.info('smart_dvs: {}'.format(smart_dvs))
            logging.info('float(dv): {}'.format(float(dv)))
            smart_dvs.append(float(dv))
        else:
            smart_dvs.append(0.0)
    # elif attr_type in ('separator'):
    #     print dv
    else:
        smart_dvs.append(0.0)
        # raise RuntimeError('Unrecognized attr_type: {}'.format(attr_type))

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

            if smart_type in lib.MULTI_ATTRIBUTE_TYPES:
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
            args['nn'] = '[{}]{}'.format(ln, ' ' * 10)
            lock = True
        else:
            logging.error("Unrecognized smart_type '{}'.".format(smart_type))
            return None

        # if dv and smart_type not in ('string', ):
        #     args['dv'] = dv

        # Print args
        for key, value in args.iteritems():
            logging.debug('    {}: {}'.format(key, value))

        attrs_args.append(args)
        n += 1

    # Create all Attributes in a row (because of maya API)
    logging.info('Creating all the attributes...')
    logging.info('attrs_args: {}'.format(attrs_args))
    for args in attrs_args:
        logging.debug('maya.cmds.addAttr({}, {})'.format(item, args))
        maya.cmds.addAttr(item, **args)

    # Check atrbiutes and list them all
    new_attrs = []
    for args in attrs_args:
        ln = args.get('ln')
        new_attr = '.'.join((item, ln))

        if not maya.cmds.objExists(new_attr):
            logging.warning('Could not create attribute {}'.format(new_attr))
            return None

        new_attrs.append(new_attr)

        # Lock State
        if smart_dvs:
            for smart_dv in smart_dvs:
                if smart_type in ('string', ):
                    maya.cmds.setAttr(new_attr, smart_dv, type=smart_type)
                else:
                    logging.info('setAttr({}, {})'.format(new_attr, smart_dv))
                    maya.cmds.setAttr(new_attr, smart_dv)

        if lock:
            maya.cmds.setAttr(new_attr, lock=True)

    if not new_attrs:
        logging.error('No attribute were created.')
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

    if smart_type in ('string', ) and dv is not None:
        maya.cmds.setAttr(output, str(dv), type='string')


    logging.debug('Succesfully Added attribute{} {}'.format(plural, output))
    return output


def get_item_attrs(item, ignore_parents_for_multi=False):
    """
    Get Item Attrs.

    Returns a list of given item's attributes
    Note: if optionnal 'ignore_parents_for_multi' argument is set to True,
    the returned list will never contain the multi attributes parent name
    (only it's children).
    """
    logging.debug("item: {}".format(item))

    if maya.cmds.objExists(item) == 0:
        raise NameError("given item '{}' doesn't exist".format(item))
    # raw_item_attrs = maya.cmds.listAttr(item, ud=True, m=False, v=True)
    raw_item_attrs = maya.cmds.listAttr(item, m=False, v=True, k=True)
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
        logging.debug("item_attrs ({}):".format(len(item_attrs)))
        for item_attr in item_attrs:
            logging.debug(item_attr)

    return item_attrs


def copy_attributes(source_item, destination_item, copy_value=False):
    '''
        Function that copies attributes from source_item to destination_item
        (and copies the value as well if argument is provided as 'True')
    '''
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
        logging.error(msg)
        raise RuntimeError(msg)

    for source_attr in source_attrs:
        logging.debug("")
        logging.debug("source_attr: {}".format(source_attr))

        source_attr_full = '.'.join([source_item, source_attr])
        # Attr Type
        logging.debug("Querying attribute type...")
        attr_type = maya.cmds.getAttr(source_attr_full, typ=True)
        logging.debug("attr_type: {}".format(attr_type))

        # Attr Value
        logging.debug("Querying attribute value...")
        tmp_value = maya.cmds.getAttr(source_attr_full)
        value = tmp_value
        if attr_type in lib.MULTI_ATTRIBUTE_TYPES:
            if isinstance(tmp_value, list):
                value = tuple(tmp_value[0])
        logging.debug("value: {}".format(value))

        # Attr Default Value
        logging.debug("Querying default value...")
        default_value = maya.cmds.addAttr(source_attr_full, q=True, dv=True)
        logging.debug("default_value: {}".format(default_value))

        # Attr Parent
        logging.debug("Querying parent...")
        parent = maya.cmds.addAttr(source_attr_full, q=True, p=True)
        logging.debug("parent: {}".format(parent))

        logging.debug("Adding:")
        logging.debug("attribute name: {}".format(source_attr))
        logging.debug("type: {}".format(attr_type))
        logging.debug("on item: {}".format(destination_item))

        if parent == source_attr:
            if attr_type != 'string':
                maya.cmds.addAttr(
                    destination_item,
                    ln=source_attr,
                    at=attr_type,
                )

                if attr_type in lib.MULTI_ATTRIBUTE_TYPES:
                    logging.debug(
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
                        logging.debug("Querying sub attribute type...")
                        sub_attr_type = maya.cmds.getAttr(
                            source_sub_attr_full, typ=True
                        )
                        logging.debug("sub_attr_type: {}".format(sub_attr_type))

                        logging.debug("Adding:")
                        logging.debug(
                            "attribute name: {}".format(source_sub_attr)
                        )
                        logging.debug("type: {}".format(sub_attr_type))
                        logging.debug("on item: {}".format(destination_item))

                        logging.debug("with parent: {}".format(source_attr))

                        maya.cmds.addAttr(
                            destination_item,
                            ln=source_sub_attr,
                            at=sub_attr_type,
                            p=source_attr)

            elif attr_type == 'string':
                maya.cmds.addAttr(
                    destination_item, ln=source_attr, dt=attr_type)

        destination_attr_full = '.'.join([destination_item, source_attr])
        if maya.cmds.objExists(destination_attr_full):
            logging.debug(
                "Added new destination_attr_full: {}"
                .format(destination_attr_full))
            maya.cmds.setAttr(destination_attr_full, cb=True)
            maya.cmds.setAttr(destination_attr_full, k=True)

            if copy_value:
                logging.debug(
                    "Copying value {} on attr of type '{}'...".format(
                        value, attr_type))
                if attr_type == 'string':
                    maya.cmds.setAttr(
                        destination_attr_full, value, type='string')
                elif attr_type in lib.MULTI_ATTRIBUTE_TYPES:
                    maya.cmds.setAttr(
                        destination_attr_full, *value)
                else:
                    maya.cmds.setAttr(destination_attr_full, value)

    destination_attrs = get_item_attrs(destination_item)
    list_tools.compare_attribute_lists(source_attrs, destination_attrs)


def get_matching_items(list1, list2):
    '''
        Function that returns a list containing only existing items in both
        lists in the same order as list1
    '''
    if not list1:
        raise NameError("list1 is empty")

    if not list2:
        raise NameError("list2 is empty")

    similar_list = []
    if list1 and list2:
        for item in list1:
            logging.debug('{}item: {}'.format('   ' * 3, item))
            if item in list2:
                logging.debug('{}is in both lists!'.format('   ' * 4))
                similar_list.append(item)
        logging.debug('similar_list: {}'.format(similar_list))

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

    if list1 and list2:
        mismatching_list1 = []
        for item in list1:
            if item not in list2:
                mismatching_list1.append(item)
        logging.debug('mismatching_list1', mismatching_list1)

        mismatching_list2 = []
        for item in list2:
            if item not in list1:
                mismatching_list2.append(item)
        logging.debug('mismatching_list2', mismatching_list2)

        return mismatching_list1, mismatching_list2


def get_alt_items(mismatching_list1, mismatching_list2, search, replace):
    '''
        Function that returns a list containing only matching items
        to mismatching_list1 from mismatching_list2 after search and replace
    '''
    logging.debug('mismatching_list1: {}'.format(mismatching_list1))
    logging.debug('mismatching_list2: {}'.format(mismatching_list2))
    logging.debug('search: {}'.format(search))
    logging.debug('replace: {}'.format(replace))

    if not mismatching_list1:
        raise NameError("mismatching_list1 is empty")

    if not mismatching_list2:
        raise NameError("mismatching_list2 is empty")

    if mismatching_list1 and mismatching_list2:
        logging.debug('mismatching_list1', mismatching_list1)
        logging.debug('mismatching_list2', mismatching_list2)

        alt_items1 = []
        alt_items2 = []
        for item in mismatching_list1:
            logging.debug("item: '{}'...".format(item))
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
                        logging.debug(
                            "Checking if alt_item '{}' exists..."
                            .format(alt_item))
                        if alt_item in mismatching_list2:
                            found = 1
                            logging.debug("Found: '{}' ".format(alt_item))
                            alt_items1.append(item)
                            alt_items2.append(alt_item)
                        else:
                            logging.debug('No')

        logging.debug('alt_items1', alt_items1)
        logging.debug('alt_items2', alt_items2)

        logging.info(
            'After mismatching list, only following attribute couples can be '
            'identified:')
        for alt_item1, alt_item2 in zip(alt_items1, alt_items2):
            logging.info('    {}  <->  {}'.format(alt_item1, alt_item2))
        return alt_items1, alt_items2


def split_attr(attr):
    '''
        Returns a list containing single children attributes from any given
        attr example: xxx.rotate --> [xxx.rotateX, xxx.rotateY, xxx.rotateZ]
    '''
    logging.debug('attr: {}'.format(attr))

    elementary_attrs = []
    object_name = attr.split('.')[0]
    attr_type = maya.cmds.getAttr(attr, type=True)
    if attr_type in lib.MULTI_ATTRIBUTE_TYPES:
        children_attrs = maya.cmds.listAttr(attr, c=True)[1:]
        # logging.debug('children_attrs:')
        for c_attr in children_attrs:
            # logging.debug('    - {}'.format(c_attr))
            e_attr = '{}.{}'.format(object_name, c_attr)
            # logging.debug('e_attr: {}'.format(e_attr))
            elementary_attrs.append(e_attr)
    else:
        elementary_attrs.append(attr)
    logging.debug('elementary_attrs:')
    for e_attr in elementary_attrs:
        logging.debug('    - {}'.format(e_attr))
    return elementary_attrs


def connect_attribute(source_attr, dest_attr, force=False):
    logging.debug(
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


def update_attr(source_attr, dest_attr, force=False):

    value = maya.cmds.getAttr(source_attr)

    locked = maya.cmds.getAttr(dest_attr, lock=True)
    if locked and force:
        logging.debug(
            "{}dest_attr '{}' is Locked."
            .format(' ' * 5 * 4, dest_attr))
        if force:
            logging.debug(
                "{}Unlocking '{}'..."
                .format(' ' * 6 * 4, dest_attr))
            maya.cmds.setAttr(dest_attr, lock=False)
            logging.debug(
                "{}Updating '{}' -> '{}'"
                .format(' ' * 6 * 4, source_attr, dest_attr))
            maya.cmds.setAttr(dest_attr, value)
            logging.debug(
                "{}Relocking '{}'..."
                .format(' ' * 6 * 4, dest_attr))
            maya.cmds.setAttr(dest_attr, lock=True)

    if not locked:
        logging.debug(
            "Updating '{}' -> '{}'".format(source_attr, dest_attr))
        maya.cmds.setAttr(dest_attr, value)


def disconnect_attr(source_attr, dest_attr):
    maya.cmds.disconnectAttr(source_attr, dest_attr)


def treat_attributes(source_attrs, dest_attrs, action, force=False):
    if not source_attrs:
        logging.debug("sources_attrs is empty.")
    if not dest_attrs:
        logging.debug("dest_attrs is empty.")

    for source_attr, dest_attr in zip(source_attrs, dest_attrs):
        logging.debug("source_attr '{}'".format(source_attr))
        logging.debug("dest_attr '{}'".format(dest_attr))
        logging.debug(
            "Checking if both attributes exist '{}' -> '{}'"
            .format(source_attr, dest_attr))
        if maya.cmds.objExists(source_attr) and maya.cmds.objExists(dest_attr):
            if action == 'connect':
                connect_attribute(source_attr, dest_attr)
            elif action == 'update':
                update_attr(source_attr, dest_attr, force=force)
            elif action == 'disconnect':
                disconnect_attr(source_attr, dest_attr)
            else:
                logging.error(
                    "Unrecognized action '{}'.".format(action))


def break_connections(attr, source=True, destination=False):
    logging.debug('breaking connections on attr: {}...'.format(attr))
    maya.cmds.undoInfo(openChunk=True)
    try:
        connections = maya.cmds.listConnections(
            attr, p=True, source=source, destination=destination)
        stored_value = maya.cmds.getAttr(attr)
        if not connections:
            logging.error('No connection found.')
            return False
        for connection in connections:
            logging.debug('{}- {}'.format(SPACE, connection))
            maya.cmds.disconnectAttr(connection, attr)
            connection_type = maya.cmds.objectType(connection)
            logging.debug(
                '{} checking connection type ({})...'.format(
                    SPACE * 2, connection_type))
            if connection_type == 'animCurveTL':
                logging.debug(
                    '{}Removing useless anim curve...'.format(SPACE * 3))
                maya.cmds.delete(connection.split('.')[0])
            else:
                logging.debug(
                    '{}connection_type {} != from {}.'.format(
                        SPACE * 3, connection_type, 'animCurveTL'))
    finally:
        maya.cmds.undoInfo(closeChunk=True)
    return True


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

    logging.debug('source_item: {}'.format(source_item))
    logging.debug('destination_item: {}'.format(destination_item))

    # source_attributes
    source_attributes = get_item_attrs(
        source_item, ignore_parents_for_multi=True)
    logging.debug('source_attributes: {}'.format(source_attributes))

    destination_attributes = get_item_attrs(destination_item)
    logging.debug('destination_attributes: {}'.format(destination_attributes))

    # matching_attributes
    logging.debug('Looking for matching_attributes...')
    matching_attributes = get_matching_items(
        source_attributes, destination_attributes
    )
    logging.debug("matching_attributes: '{}'".format(matching_attributes))

    # mismatching_attributes
    logging.debug('Looking for mismatching_attributes...')
    mismatching_attributes1, missmatching_attributes2 = get_mismatching_items(
        source_attributes, destination_attributes
    )
    logging.debug(
        "mismatching_attributes1: '{}'".format(mismatching_attributes1))
    logging.debug(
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
        logging.debug('alt_attributes1: {}'.format(alt_attributes1))
        logging.debug('alt_attributes2: {}'.format(alt_attributes2))

        # source_attributes
        source_attributes.extend(alt_attributes1)

        # destination_attributes
        destination_attributes.extend(alt_attributes2)

    logging.debug('source_attributes: {}'.format(source_attributes))
    logging.debug('destination_attributes: {}'.format(destination_attributes))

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
    """Lock Attributes."""
    if not attributes:
        raise NameError("No attribute given.")
    for attribute in attributes:
        if maya.cmds.objExists(attribute) == 0:
            raise NameError("attribute {} doesn't exist".format(attribute))

        logging.debug(
            "Locking attribute '{}' (lock={}, keyable={}, channelBox={})"
            .format(attribute, lock, keyable, channelBox))
        maya.cmds.setAttr(
            attribute, lock=lock, keyable=keyable, channelBox=channelBox)


def get_attr_variations(item=None, attr=None, time_range=None, time_step=1):
    """
    Get Att Variations.

    function that returns the variation on an attribute's value over time_range
    by time_step (which is set to 1 by default).
    """
    if not time_range:
        logging.warning('Need to specify a time_range.')
        return None

    if not time_step:
        logging.warning('Need to specify a time_step.')
        return None

    if not item:
        logging.warning('Need to specify an item.')
        return None

    if not attr:
        logging.warning('Need to specify an attr.')
        return None

    attribute = '.'.join([item, attr])
    if not maya.cmds.objExists(attribute):
        logging.warning('attribute {} does not exist'.format(attribute))
        return None

    min_time = time_range[0]
    max_time = time_range[1]

    scaled_min_time = int(min_time * 100)
    scaled_max_time = int(max_time * 100)

    attr_values = []
    for scaled_time in range(scaled_min_time, scaled_max_time):
        logging.debug('scaled_time: {}'.format(scaled_time))
        time = float(scaled_time) / 100
        logging.debug('time: {}'.format(time))
        attr_values.append(maya.cmds.getAttr(attribute, time=time))

    max_value = max(attr_values)
    min_value = min(attr_values)
    variation_delta = max_value - min_value

    print(
        "within the time range {} - {}, attribute {} hax a max variation of {}"
        .format(min_time, max_time, attribute, variation_delta))

    return variation_delta


def set_attr_value(attr, value):
    settings = {}
    if maya.cmds.getAttr(attr, type=True) == 'string':
        settings['type'] = 'string'
    logging.debug('Setting value: {}...'.format(value))
    maya.cmds.setAttr(attr, value, **settings)
    return maya.cmds.getAttr(attr)

def update_attr(full_attr, value):
    '''
        Check if given attr exists and creates it if not, and then sets it's
        value  to given value
    '''

    logging.debug('full_attr: {}'.format(full_attr))

    if not maya.cmds.objExists(full_attr):
        logging.debug('{}Creating attr...'.format(SPACE))
        item, attr_name = full_attr.split('.')
        value_type = type(value)
        if value_type in (str, unicode):
            attr = add_attr(item, 'string', attr_name)
        elif value_type is float:
            attr = add_attr(item, 'double', attr_name)
        else:
            raise TypeError(
                "Unable to guess attribute type from value_type '{}'.".format(
                    value_type))
    else:
        attr = full_attr
    logging.debug('attr: {}'.format(attr))

    # Update
    logging.debug("{}Setting value '{}'...".format(SPACE, value))
    new_value = set_attr_value(attr, value)
    logging.debug("{}new_value: {}".format(SPACE, new_value))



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


def check_anim_controllers_list(anim_controllers=[]):
    logger = logging.getLogger()

    # Check given anim_controllers' list
    if not anim_controllers:
        logging.debug(
            "{}Error: No anim controller was provided.".format(SPACE * 2))
        return 0

    for anim_controller in anim_controllers:
        logging.debug('{}{}'.format(SPACE * 2, anim_controller))

    return 1


def restore_default_values(anim_controllers):
    logger = logging.getLogger()

    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    logging.debug(
        "{}Restoring Every Attribute's Default Value...".format(SPACE))

    logging.debug('{}anim_controllers: {}'.format(SPACE, anim_controllers))
    apply_resetAttribut(listObj=anim_controllers)
    logging.debug("{}Done.".format(SPACE * 1))


def show_item_joint_orient(item, keyable=True):
    for axis in 'xyz':
        maya.cmds.setAttr('{}.jo{}'.format(item, axis), k=keyable)


def show_items_joint_orient(items, keyable=True):
    maya.cmds.undoInfo(openChunk=True)
    for item in items:
        show_item_joint_orient(item, keyable=keyable)
    maya.cmds.undoInfo(closeChunk=True)
