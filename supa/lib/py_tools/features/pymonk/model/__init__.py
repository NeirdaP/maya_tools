from .character.limbs.limb import limb_loc
from smks_core.logging import LOGGER
from smks_core.utils.maya import pymel_tools


def get_root_loc(character_name=None):
    """
    Return an already existing or a new RootLoc instance
    :param character_name:
    :type character_name:
    :return: Pymel VirtualClass RootLoc instance
    :rtype: RootLoc
    """
    LOGGER.info('Getting root_loc...')
    transform = pymel_tools.get_virtual_instance_from_name(
        'root', limb_loc.LimbLoc)
    # transform.initialize('root', side=None, character_name=character_name)

    return transform


def list_root_locs():
    """
    List all existing instances of LimbLoc with 'root' limb_type in the scene.
    :return: a list of LimbLoc instances.
    :rtype: list
    """
    return limb_loc.list_root_locs()


def get_existing_char_names():
    root_locs = limb_loc.list_root_locs()
    existing_char_names = [_.character_name.get() for _ in root_locs]
    LOGGER.info('existing_char_names: {}'.format(existing_char_names))
    return existing_char_names


def create_char(name):
    """
    Create a new limb_loc and initializes it with limb_type 'root' and given
    name as character_name. Only one limb_loc of limb_type 'root' can exist
    in a Scene
    :param name: the name of the new character
    :type name: str, unicode
    :raises RuntimeError: if a root_loc already exists.
    :return: limb_loc of limb_type 'root'
    :rtype: LimbLoc
    """
    root_locs = limb_loc.list_root_locs()
    if root_locs:
        raise RuntimeError('Only one character can be created per Scene. '
                           'Please rename existing character \'{}\' or delete '
                           'it before creating a new one.'.format(root_locs))
    LOGGER.debug('Creating new char named: {}...'.format(name))
    # Initialize Root Limb
    new_root_loc = get_root_loc(name)
    LOGGER.info('new_root_loc: {}'.format(new_root_loc))
    new_root_loc.initialize(type='root', character_name=name)


def get_char_name_from_root_loc(root_loc_name):
    """
    Get a character_name string from a Pymel RootLoc VirtualClass Instance
    :param name: name of the required RootLoc
    :type name: str or unicode
    :return: existing RootLoc instance with given name
    :rtype: RootLoc
    """
    root_loc_instance = get_existing_root_loc(root_loc_name)
    return root_loc_instance.character_name.get()


def get_root_loc_from_char_name(char_name):
    """
    Return a root_loc instance if it holds the required char_name
    :param char_name: character name awaited to be stored in root_loc attribute
    :type char_name: str, unicode
    :return: RootLoc instance associated with character_name
    :rtype: RootLoc
    """
    root_locs = limb_loc.list_root_locs()
    for root_loc in root_locs:
        if root_loc.character_name.get() == char_name:
            return root_loc


def create_new_limb_loc(limb_type):
    if limb_type == 'root':
        raise TypeError('Please use create_char function to create root '
                        'LimbLoc.')
    new_limb_loc = get_root_loc(name)
    LOGGER.info('new_limb_loc: {}'.format(new_limb_loc))
    new_limb_loc.initialize(type=limb_type)
    return new_limb_loc
