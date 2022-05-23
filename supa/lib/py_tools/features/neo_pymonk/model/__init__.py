from .character.limbs import root_loc
from smks_core.logging import LOGGER


# class Model(object):
#     """
#     Le Model regroupe differentes actions operees sur la scene Maya
#     """
#
#     def __init__(self):
#         super(Model, self).__init__()


def get_existing_root_locs():
    return root_loc.list_root_locs()


def get_existing_char_names():
    root_locs = get_existing_root_locs()
    existing_char_names = [_.character_name.get() for _ in root_locs]
    LOGGER.info('existing_char_names: {}'.format(existing_char_names))
    return existing_char_names

# def get_chars():
#     return [_.name() for _ in self.existing_root_locs]


def create_char(name):
    LOGGER.debug('Creating new char named: {}...'.format(name))
    # Initialize Root Limb
    new_root_loc = root_loc.get_root_loc(name)
    LOGGER.info('new_root_loc: {}'.format(new_root_loc))


def get_root_loc_from_char_name(char_name):
    """
    Get a Pymel RootLoc VirtualClass Instance from name
    :param name: name of the required RootLoc
    :type name: str or unicode
    :return: existing RootLoc instance with given name
    :rtype: RootLoc
    """
    return root_loc.get_root_loc_from_char_name(char_name)


def get_char_name_from_root_loc(root_loc_name):
    """
    Get a character_name string from a Pymel RootLoc VirtualClass Instance
    :param name: name of the required RootLoc
    :type name: str or unicode
    :return: existing RootLoc instance with given name
    :rtype: RootLoc
    """
    root_loc_instance = root_loc.get_existing_root_loc(root_loc_name)
    return root_loc_instance.character_name.get()
