import maya.cmds
import logging
from supa.tools.lib.py_tools.maya import display, name, get_type_objects
reload(get_type_objects)

SPACE = ' ' * 4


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
    logging.info("Creating set named '{}'...".format(set_name))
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
            logging.warning(
                "A set named '{}' already exists. New created set is named "
                "'{}' instead.".format(set_name, new_set))
        logging.info(
            "Successfully created set  '{}'  with  {}  members."
            .format(new_set, len(set_members)))
    return new_set


def create_pattern_set(
        name_pattern, set_name='new_auto_set#', remove_name_pattern=None,
        fill_existing=False, delete_old=False):
    logging.info("Creating pattern set with set_name '{}'".format(set_name))
    logging.info("    name_pattern '{}'".format(name_pattern))
    logging.info("    remove_name_pattern '{}'".format(remove_name_pattern))

    items_from_pattern = name.get_items_from_name_pattern(name_pattern)

    logging.info(
        '{} members found from name_pattern'.format(len(items_from_pattern)))
    set_members = list(items_from_pattern)
    if remove_name_pattern:
        unwanted_items = name.get_items_from_name_pattern(remove_name_pattern)
        if unwanted_items:
            logging.info(
                '{} unwanted_items found from remove_name_pattern.'
                .format(len(unwanted_items)))
            for unwanted_item in unwanted_items:
                logging.info('    -{}'.format(unwanted_item))

            set_members = [
                item for item in items_from_pattern
                if item not in unwanted_items
            ]

    logging.debug('set_members ({}): '.format(len(set_members)))
    for member in set_members:
        logging.debug('    {}'.format(member))

    new_set = create_set(
        set_members, set_name=set_name, fill_existing=fill_existing,
        delete_old=delete_old)
    logging.info('new_set: {}'.format(new_set))
    return


def create_type_set(
        item_type, set_name='new_auto_set#', remove_name_pattern=None,
        fill_existing=False, delete_old=False):
    logging.info("Creating type set with set_name '{}'".format(set_name))
    logging.info("{}item_type: '{}'".format(SPACE, item_type))
    logging.info("{}remove_name_pattern '{}'".format(SPACE, remove_name_pattern))

    items_from_pattern = get_type_objects.get_type_objects_from_selected(
        item_type, full_scene=True)

    logging.info(
        '{} members found from item_type'.format(len(items_from_pattern)))
    set_members = list(items_from_pattern)
    logging.debug('set_members ({}): '.format(len(set_members)))

    for member in set_members:
        logging.debug('    {}'.format(member))

    new_set = create_set(
        set_members, set_name=set_name, fill_existing=fill_existing,
        delete_old=delete_old)
    logging.info('new_set: {}'.format(new_set))
    return new_set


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
    logging.debug('item: {}'.format(item))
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
    logging.info('Created {} locator{}'.format(amount, 's' * plural))
    return locators
