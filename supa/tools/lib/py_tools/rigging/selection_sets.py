import maya.cmds as mc
import logging
from supa.tools.lib.py_tools.maya import name, get_type_objects
from . import lib

SPACE = ' ' * 4


def plural(input_list):
    return ('s' * len(input_list) > 1)


def create_set(
        set_limbs, set_name='new_auto_set#', fill_existing=False,
        delete_old=False):
    logging.info("Creating set named '{}'...".format(set_name))
    if mc.objExists(set_name):
        if delete_old:
            mc.delete(set_name)
        else:
            if fill_existing:
                mc.sets(set_limbs, addElement=set_name)
                return set_name

    new_set = mc.sets(set_limbs, name=set_name)
    if new_set:
        if new_set != set_name:
            logging.warning(
                "A set named '{}' already exists. New created set is named "
                "'{}' instead.".format(set_name, new_set))
        logging.info(
            "Successfully created set  '{}'  with  {}  limbs."
            .format(new_set, len(set_limbs)))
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

    logging.info('{}{} limbs found from name_pattern'.format(
        SPACE * (indent + 1), len(items_from_pattern)))
    set_limbs = list(items_from_pattern)
    if remove_name_pattern:
        unwanted_items = name.get_items_from_name_pattern(remove_name_pattern)
        if unwanted_items:
            logging.info(
                '{}{} unwanted_items found from remove_name_pattern.'.format(
                    SPACE * (indent + 2), len(unwanted_items)))
            for unwanted_item in unwanted_items:
                logging.info(
                    '{}- {}'.format(SPACE * (indent + 3), unwanted_item))

            set_limbs = [
                item for item in items_from_pattern
                if item not in unwanted_items
            ]

    logging.debug(
        '{}set_limbs ({}): '.format(SPACE * indent, len(set_limbs)))
    for limb in set_limbs:
        logging.debug('{}- {}'.format(SPACE * (indent + 1), limb))

    new_set = create_set(
        set_limbs, set_name=set_name, fill_existing=fill_existing,
        delete_old=delete_old)
    logging.info('{}new_set: {}'.format(SPACE * indent, new_set))
    return new_set


def create_suffix_sets(suffixes=[], global_set=False, indent=0):
    """
    for each given input suffix in suffixes list, creates a selection set based
    on name pattern and groups all created sets into a global 'all_anim_set'.
    """
    suffix_sets = {}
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
            suffix_sets[suffix] = new_set
        else:
            logging.info(
                "{}Newly created set '{}' is empty and will be aotumatically "
                "deleted.".format(SPACE * indent, new_set))
            mc.delete(new_set)
    logging.info('{}Created {} new set{}'.format(
        SPACE * indent, len(suffix_sets), plural(suffix_sets)))

    # if global_set:
    #     all_anim_set = mc.sets(new_sets, name=lib.GLOBAL_ANIM_SELECTION_SET)
    #     return [all_anim_set]
    # else:
    #     return new_sets
    return suffix_sets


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
        '{} limbs found from item_type'.format(len(items_from_pattern)))
    set_limbs = list(items_from_pattern)
    logging.debug('set_limbs ({}): '.format(len(set_limbs)))

    for limb in set_limbs:
        logging.debug('    {}'.format(limb))

    new_set = create_set(
        set_limbs, set_name=set_name, fill_existing=fill_existing,
        delete_old=delete_old)
    logging.info('new_set: {}'.format(new_set))
    return new_set


class SelectionSets(object):
    def __init__(self, *args, **kwargs):
        super(SelectionSets, self).__init__(*args, **kwargs)
        self._sided = ('arm', 'leg', 'spine', 'head')
        self._sides = ('clr')
        self._suffixes = ('anim', )
        self._patterns_dict = {
            'arm': (
                'clavicle',
                'arm',
                'hand',
                'finger',
            ),
            'leg': ('leg', 'foot'),
            'spine': ('lowerBody', 'midBody', 'upperBody'),
            'head': ('lowerNeck', 'midNeck', 'upperNeck', 'head')
        }

    @property
    def suffixes(self):
        return self._suffixes

    @property
    def sides(self):
        return self._sides

    @property
    def sided(self):
        return self._sided

    @property
    def patterns(self):
        return self._patterns_dict

    @property
    def created_sets(self):
        created_sets = []
        created_sets += self.suffix_sets.values()
        created_sets += self.limb_sets
        return created_sets

    @staticmethod
    def get_members_from_pattern(limb_pattern_parts, indent=0):
        limb_pattern = '_'.join(limb_pattern_parts)
        logging.info('{}Searching with limb_pattern: {}'.format(
            SPACE * indent, limb_pattern))
        members = mc.ls(limb_pattern)
        amount = 0
        if members:
            amount = len(members)
        logging.info('{}Found {} members'.format(SPACE * (indent + 1), amount))
        return members

    def create_all_anim_set(self):
        self.all_anim_set = mc.sets(
            self.created_sets, name=lib.GLOBAL_ANIM_SELECTION_SET)

    def create_suffix_sets(self):
        self.suffix_sets = create_suffix_sets(self.suffixes)

    def create_limb_set(
            self, set_name_parts, limb_pattern_parts, sub_limbs, suffix,
            side=None, indent=0):
        new_set = None
        if side:
            set_name_parts.insert(0, side)
            limb_pattern_parts = [side, ]
        set_name = '_'.join(set_name_parts)
        for sub_limb in sub_limbs:
            logging.info('{}sub_limb: {}'.format(
                SPACE * (indent + 1), sub_limb))
            limb_pattern_parts.append('{}*'.format(sub_limb))
            limb_pattern_parts.append(suffix)
            set_members = self.get_members_from_pattern(
                limb_pattern_parts, indent=indent + 2)
            if set_members:
                logging.info('{}{}set_members found'.format(
                    SPACE * (indent + 2), len(set_members)))
                new_set = mc.sets(set_members, name=set_name)
                mc.sets(set_members, remove=self.suffix_sets.get(suffix))
            else:
                logging.info('{}No set_members found'.format(
                    SPACE * (indent + 2), len(set_members)))
        return new_set

    def create_character_sets(self, indent=0):
        logging.info('{}Creating character sets...'.format(SPACE * indent))

        self.create_suffix_sets()

        self.limb_sets = []
        for suffix in self.suffixes:
            logging.info('{}suffix: {}'.format(SPACE * (indent + 1), suffix))
            for limb, sub_limbs in self.patterns.iteritems():
                logging.info('{}limb: {}'.format(SPACE * (indent + 2), limb))
                logging.info('{}sub_limbs: {}'.format(
                    SPACE * (indent + 2), sub_limbs))
                mc.select(clear=True)
                set_name_parts = [limb, 'set']
                limb_pattern_parts = []
                if limb in self.sided:
                    logging.info('{}Is sided'.format(SPACE * (indent + 3)))
                    for side in self.sides:
                        logging.info('{}side: {}'.format(
                            SPACE * (indent + 4), side))
                        new_set = self.create_limb_set(
                            set_name_parts, limb_pattern_parts, sub_limbs,
                            suffix, side=side, indent=5)
                        if new_set:
                            self.limb_sets.append(new_set)
                else:
                    logging.info('{}Not sided'.format(
                        SPACE * (indent + 3)))
                    new_set = self.create_limb_set(
                        set_name_parts,
                        limb_pattern_parts, sub_limbs, suffix, indent=4)
                    if new_set:
                        self.limb_sets.append(new_set)

        self.all_anim_set = self.create_all_anim_set()
        logging.info('{}self.all_anim_set: {}'.format(
            SPACE * indent, self.all_anim_set))
        return self.all_anim_set
