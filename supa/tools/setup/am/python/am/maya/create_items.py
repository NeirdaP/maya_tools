import maya.cmds
import logging
from supa_python.maya import display, name
reload(display)
reload(name)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


def create_transform():
    '''
    Create a maya transform node at given coordinates or snap it on given
    reference item
    '''
    transform = maya.cmds.createNode()
    return transform


def create_set(
        set_members, set_name='new_auto_set#', fill_existing=False,
        delete_old=False):
    logger = logging.getLogger(':')
    logger.setLevel(logging.INFO)
    logger.info("Creating set named '{}'...".format(set_name))
    if maya.cmds.objExists(set_name):
        if delete_old:
            maya.cmds.delete(set_name)
        else:
            if fill_existing:
                maya.cmds.sets(set_members, addElement=set_name)
                return set_name

    new_set = maya.cmds.sets(set_members, name=set_name)
    if new_set:
        if new_set != set_name:
            logger.warning(
                "A set named '{}' already exists. New created set is named "
                "'{}' instead.".format(set_name, new_set))
        logger.info(
            "Successfully created set  '{}'  with  {}  members."
            .format(new_set, len(set_members)))
    return new_set


def create_pattern_set(
        name_pattern, set_name='new_auto_set#', remove_name_pattern=None,
        fill_existing=False, delete_old=False):
    logger = logging.getLogger(':')
    logger.setLevel(logging.INFO)
    logger.info("Creating pattern set with set_name '{}'".format(set_name))
    logger.info("    name_pattern '{}'".format(name_pattern))
    logger.info("    remove_name_pattern '{}'".format(remove_name_pattern))

    items_from_pattern = name.get_items_from_name_pattern(name_pattern)

    logger.info(
        '{} members found from name_pattern'.format(len(items_from_pattern)))
    set_members = list(items_from_pattern)
    if remove_name_pattern:
        unwanted_items = name.get_items_from_name_pattern(remove_name_pattern)
        if unwanted_items:
            logger.info(
                '{} unwanted_items found from remove_name_pattern.'
                .format(len(unwanted_items)))
            for unwanted_item in unwanted_items:
                logger.info('    -{}'.format(unwanted_item))

            set_members = [
                item for item in items_from_pattern
                if item not in unwanted_items
            ]

    logger.debug('set_members ({}): '.format(len(set_members)))
    for member in set_members:
        logger.debug('    {}'.format(member))

    return create_set(
        set_members, set_name=set_name, fill_existing=fill_existing,
        delete_old=delete_old)


def snap_item(item, reference_item=None, item_coordinates=None):
    if not item_coordinates and not reference_item:
        return False

    if item_coordinates:
        maya.cmds.xform()
        return True
    elif reference_item:
        return True


def create_item(
        item_type=None, name='', transform_reference=None, parent=None):
    logger = logging.getLogger('create_item')
    logger.setLevel(logging.DEBUG)

    item = None
    if item_type == 'locator':
        item = maya.cmds.spaceLocator(name=name)[0]
    else:
        raise TypeError("Unrecognized type '{}'".format(item_type))

    print "Created item: {}".format(item)
    if transform_reference:
        if maya.cmds.objExists(transform_reference):
            matrix = maya.cmds.xform(
                transform_reference, q=True, ws=True, matrix=True)
            maya.cmds.xform(item, ws=True, matrix=matrix)
    if parent:
        if maya.cmds.objExists(parent):
            maya.cmds.parent(item, parent)
            print(
                "Parented item '{}' to parent '{}'".format(item, parent))
    logger.debug('item: {}'.format(item))
    return item


def create_locator(name='', transform_reference=None, parent=None):
    locator = create_item(
        item_type='locator',
        name=name,
        transform_reference=transform_reference,
        parent=parent)
    return locator


def create_snapped_locators(add_frame=True):
    current_frame = ''
    if add_frame:
        current_frame = '_f{}'.format(int(maya.cmds.currentTime(q=True)))
    selected_transforms = maya.cmds.ls(sl=True, type='transform')
    locators = []
    if selected_transforms:
        for transform in selected_transforms:
            locator = create_locator(
                name='{}{}_loc'.format(transform, current_frame),
                transform_reference=transform,
                parent=None)
            display.set_color(locator, 'yellow')
            locators.append(locator)
    plural = False
    amount = len(locators)
    if amount > 1:
        plural = True
    LOGGER.info('Created {} locator{}'.format(amount, 's' * plural))
    return locators
