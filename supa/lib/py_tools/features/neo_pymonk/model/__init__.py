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
    existing_char_names = [_.char_name for _ in root_locs]
    LOGGER.info('existing_char_names: {}'.format(existing_char_names))
    return existing_char_names

def get_chars():
    return [_.name() for _ in self.existing_root_locs]

def create_char(name):
    LOGGER.debug('Creating new char nammed: {}...'.format(name))
    # Initialize Root Limb
    new_root_loc = root_loc.get_root_loc(name)
    LOGGER.info('new_root_loc: {}'.format(new_root_loc))

def get_existing_root_loc(name):
    """
    Get a Pymel RootLoc VirtualClass Instance from name
    :param name: name of the required RootLoc
    :type name: str or unicode
    :return: existing RootLoc instance with given name
    :rtype: RootLoc
    """
    return root_loc.get_existing_root_loc(name)
