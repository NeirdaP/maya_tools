import maya.cmds as mc
import logging
from supa.tools.lib.py_tools.maya import name, get_type_objects
from . import lib

SPACE = ' ' * 4


def plural(input_list):
    return ('s' * len(input_list) > 1)


def create_set(
        set_members, set_name='new_auto_set#', fill_existing=False,
        delete_old=False):
    logging.info("Creating set named '{}'...".format(set_name))
    if mc.objExists(set_name):
        if delete_old:
            mc.delete(set_name)
        else:
            if fill_existing:
                mc.sets(set_members, addElement=set_name)
                return set_name

    new_set = mc.sets(set_members, name=set_name)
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
        fill_existing=False, delete_old=False, indent=0):
    logging.info("{}Creating pattern set with set_name '{}'".format(
        SPACE * indent, set_name))
    logging.info("{}name_pattern '{}'".format(
        SPACE * (indent + 1), name_pattern))
    logging.info("{}remove_name_pattern '{}'".format(
        SPACE * (indent + 1), remove_name_pattern))

    items_from_pattern = name.get_items_from_name_pattern(name_pattern)

    logging.info('{}{} members found from name_pattern'.format(
        SPACE * (indent + 1), len(items_from_pattern)))
    set_members = list(items_from_pattern)
    if remove_name_pattern:
        unwanted_items = name.get_items_from_name_pattern(remove_name_pattern)
        if unwanted_items:
            logging.info(
                '{}{} unwanted_items found from remove_name_pattern.'.format(
                    SPACE * (indent + 2), len(unwanted_items)))
            for unwanted_item in unwanted_items:
                logging.info(
                    '{}- {}'.format(SPACE * (indent + 3), unwanted_item))

            set_members = [
                item for item in items_from_pattern
                if item not in unwanted_items
            ]

    logging.debug(
        '{}set_members ({}): '.format(SPACE * indent, len(set_members)))
    for member in set_members:
        logging.debug('{}- {}'.format(SPACE * (indent + 1), member))

    new_set = create_set(
        set_members, set_name=set_name, fill_existing=fill_existing,
        delete_old=delete_old)
    logging.info('{}new_set: {}'.format(SPACE * indent, new_set))
    return new_set


def create_suffix_sets(suffixes=[], global_set=True, indent=0):
    """
    for each given input suffix in suffixes list, creates a selection set based
    on name pattern and groups all created sets into a global 'all_anim_set'.
    """
    new_sets = []
    for suffix in suffixes:
        set_name = '_'.join([suffix, 'set'])
        kwargs = {
            'remove_name_pattern': None,
            'fill_existing': True,
            'delete_old': False
        }
        new_set = create_pattern_set(
            '*_{}'.format(suffix), set_name=set_name, **kwargs)
        if mc.sets(new_set, q=True):
            new_sets.append(new_set)
        else:
            logging.info(
                "{}Newly created set '{}' is empty and will be aotumatically "
                "deleted.".format(SPACE * indent, new_set))
            mc.delete(new_set)
    logging.info('{}Created {} new set{}'.format(
        SPACE * indent, len(new_sets), plural(new_sets)))

    if global_set:
        all_anim_set = mc.sets(new_sets, name=lib.GLOBAL_ANIM_SELECTION_SET)
        return [all_anim_set]
    else:
        return new_sets


def create_type_set(
        item_type, set_name='new_auto_set#', remove_name_pattern=None,
        fill_existing=False, delete_old=False):
    logging.info("Creating type set with set_name '{}'".format(set_name))
    logging.info("{}item_type: '{}'".format(SPACE, item_type))
    logging.info("{}remove_name_pattern '{}'".format(
        SPACE, remove_name_pattern))

    items_from_pattern = get_type_objects.get_items_of_type(
        object_type=item_type)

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
