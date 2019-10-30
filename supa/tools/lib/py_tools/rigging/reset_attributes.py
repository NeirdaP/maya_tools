"""Reset Attributes."""
import logging
import traceback
import maya.cmds
import ast
from . import lib
from supa.tools.lib.py_tools.maya import attributes
# reload(attributes)
# reload(lib)


def add_resetAttribut(listObj=[]):
    """Add Reset Attribut Feature."""
    if not listObj:
        listObj = maya.cmds.ls(sl=True)

    for obj in listObj:
        logging.debug('{}Object: {}'.format(SPACE * 3, obj))

        # List all keyable attributs
        logging.debug('{}List all keyable attributes...'.format(SPACE * 3))
        all_attr = maya.cmds.listAttr(obj, k=True, u=True, se=True)
        if all_attr:
            for attr in all_attr:
                logging.debug('{}{}'.format(SPACE * 5, attr))

            # Remove attribut in use and vector attributs
            logging.debug(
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

                    logging.debug(
                        '{}Attribute: {} (type: {}) (connections: {})'
                        .format(
                            SPACE * 6, attribut, typeAt,
                            connections_amount)
                    )
                    if input_connections:
                        logging.debug(
                            '{}has input connections and will be ignored'
                            .format(SPACE * 7, attribut)
                        )
                    if typeAt in ignored_types:
                        logging.debug(
                            '{}is a {} attribute and will be ignored'
                            .format(SPACE * 7, attribut, typeAt)
                        )

                    if input_connections or typeAt in ignored_types:
                        logging.debug(
                            '{}Ignoring {}.'.format(SPACE * 7, attribut)
                        )
                    else:
                        logging.debug(
                            '{}is a valid attribute.'
                            .format(SPACE * 7, attribut)
                        )
                        valid_attrs.append(attribut)
                except Exception:
                    traceback.print_exc()

            if not valid_attrs:
                logging.debug(
                    '{}No valid attribute could be found on {}.'
                    .format(SPACE * 5, obj)
                )
                return

            logging.debug(
                '{}List of valid attributes of {}...'
                .format(SPACE * 4, obj)
            )
            for valid_attr in valid_attrs:
                logging.debug('{}'.format(SPACE * 5, valid_attr))

            # Create dictionnary
            logging.debug('{}Creating dictionnary...'.format(SPACE * 4))
            d_attr = {}
            for attr in valid_attrs:
                logging.debug('{}attr: {}'.format(SPACE * 5, attr))

                full_attr_name = '{}.{}'.format(obj, attr)
                logging.debug(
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
                logging.debug(
                    '{}Reset value updated on: {}'.format(SPACE * 5, obj)
                )
            else:
                maya.cmds.addAttr(obj, ln='resetAttr', dt='string')
                maya.cmds.setAttr(
                    (obj + '.resetAttr'), rstAt_val,
                    lock=True, type='string'
                )
                logging.debug(
                    '{}Reset attribut created on: {}'
                    .format(SPACE * 5, obj)
                )


def store_default_values(anim_controllers=[]):
    """Store DEfault Values."""
    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    logging.debug("{}Storing Every Attribute's Default Value...".format(SPACE))

    logging.debug('{}anim_controllers: {}'.format(SPACE, anim_controllers))
    add_resetAttribut(listObj=anim_controllers)
    logging.debug("{}Done.".format(SPACE))


def get_stored_reset_attr_data(item):
    """Get Stored Reset Attr Data."""
    logging.debug('Getting stored_reset_attr_data...')
    logging.debug('lib.RESET_ATTR_NAME: {}'.format(lib.RESET_ATTR_NAME))
    reset_data_attr = '.'.join([item, lib.RESET_ATTR_NAME])
    stored_reset_attr_data = None
    if maya.cmds.objExists(reset_data_attr):
        stored_reset_attr_data = ast.literal_eval(
            maya.cmds.getAttr(reset_data_attr))
    logging.debug('stored_reset_attr_data: {}'.format(stored_reset_attr_data))
    return stored_reset_attr_data


def get_reset_attr_data(item):
    """Get Reset Attribut Data."""
    logging.debug('Getting reset_attr_data...')
    reset_attr_data = {}
    attrs = attributes.get_item_attrs(item)
    if not attrs:
        return reset_attr_data
    if lib.RESET_ATTR_NAME in attrs:
        attrs.remove(lib.RESET_ATTR_NAME)
    for attr in attrs:
        logging.info(attr)
        attr_type = maya.cmds.getAttr('.'.join([item, attr]), type=True)
        logging.info('    {}'.format(attr_type))
        if attr_type not in lib.NON_RESETABLE_ATTRIBUTE_TYPES:
            reset_attr_data[attr] = maya.cmds.getAttr('.'.join([item, attr]))
    return reset_attr_data


def store_reset_attr_data(item):
    """Store Reset Attribute Data."""
    logging.debug('Setting reset_attr_data...')
    if not maya.cmds.objExists(item):
        logging.warning("item: {} doesn't exist.".format(item))
        return False
    # Get reset data dictionnary
    reset_attr_data = get_reset_attr_data(item)
    if not reset_attr_data:
        logging.warning(
            "No reset_attr_data could be found for item: {}."
            .format(item))
        return False
    # Convert it as a string
    str_reset_attr_data = str(reset_attr_data)
    reset_data_attr = '.'.join([item, lib.RESET_ATTR_NAME])
    if not maya.cmds.objExists(reset_data_attr):
        logging.info(
            "Item '{}' has no {} attribute yet. Creating it..."
            .format(item, lib.RESET_ATTR_NAME))
        maya.cmds.addAttr(item, ln=lib.RESET_ATTR_NAME, dt='string')
        maya.cmds.setAttr(reset_data_attr, lock=False)

    locked = maya.cmds.getAttr(reset_data_attr, lock=True)
    if locked:
        logging.info(
            "reset_data_attr '{}' is locked. Unlocking it to update it..."
            .format(reset_data_attr))
        maya.cmds.setAttr(reset_data_attr, lock=False)
    # Set reset_data_attr's value to str_reset_attr_data
    maya.cmds.setAttr(reset_data_attr, str_reset_attr_data, type='string')
    if locked:
        logging.info(
            "Re-locking reset_data_attr '{}'..."
            .format(reset_data_attr))
        maya.cmds.setAttr(reset_data_attr, lock=True)
    logging.info("Successfully stored reset data.")
    return True


def apply_resetAttribut(listObj=[]):
    """Apply Reset Attribut."""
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
                            logging.debug(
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

                    if typeAt in lib.NON_RESETABLE_ATTRIBUTE_TYPES:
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

def apply_reset_attr_data(item, attr_filter=(False, False, False)):
    """Apply Reset Attr Data."""
    logging.info('item: {}'.format(item))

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
    logging.debug('attrs_long_name: {}...'.format(attrs_long_name))
    logging.debug('attrs_short_name: {}...'.format(attrs_short_name))

    filtered_attrs = []
    for long_name_attr, short_name_attr in \
            zip(attrs_long_name, attrs_short_name):
        for axis in ('x', 'y', 'z'):
            filtered_attrs.append('{}{}'.format(short_name_attr, axis))
            filtered_attrs.append(
                '{}{}'.format(long_name_attr, axis.capitalize()))
    logging.debug('filtered_attrs: {}...'.format(filtered_attrs))

    reset_attr_data = get_stored_reset_attr_data(item)
    if reset_attr_data:
        for attr, value in reset_attr_data.iteritems():
            logging.debug('attr: {}...'.format(attr))
            locked = maya.cmds.getAttr('.'.join([item, attr]), lock=True)
            if not locked:
                if filtered_attrs:
                    if attr in filtered_attrs:
                        logging.debug('Attr is in filtered_attrs...')
                        logging.debug(
                            'Setting value {} on attr {}...'
                            .format(attr, value))
                        maya.cmds.setAttr('.'.join([item, attr]), value)
                else:
                    logging.debug(
                        'Setting value {} on attr {}...'.format(attr, value))
                    maya.cmds.setAttr('.'.join([item, attr]), value)
