from . import char_loc
from .limbs import Root
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.logging import LOGGER


class Character(object):
    def __init__(self, name):
        super(Character, self).__init__()
        # Initialize Character
        self._builder = None
        self._char_loc = char_loc.create_new_char_loc(name)
        self._naming_convention = DEFAULT_NAMING_CONVENTION

        # Initialize Limbs
        self._root = Root(self, parent=None)
        self._limb_count = 0
        self._limb_types = []

    @property
    def naming_convention(self):
        return self._naming_convention

    @property
    def char_loc(self):
        return self._char_loc

    @property
    def root(self):
        return self._root

    def get_char_graph_dict(self):
        return self.root.get_graph_dict()

    def finalize(self, limb):
        LOGGER.debug('finalize: {}'.format(limb))
        limb.set_global_index(self._limb_count)
        self._limb_count += 1
        self._limb_types.append(limb.type)

    def get_increment(self, limb_type, global_index, indent=0):
        """
        Return the computed increment for any given limb_type and global_index
        in the hierarchy.
        """
        ind = Indent(indent)
        LOGGER.debug('{}Getting increment from:'.format(ind.nt()))
        LOGGER.debug('{}- limb_type: {}'.format(ind.nt(1), limb_type))
        LOGGER.debug('{}- global_index: {}'.format(ind.nt(1), global_index))
        self._limb_types[global_index] = limb_type
        increment = 0
        type_indexes = [
            i for i, _type in enumerate(self._limb_types)
            if _type == limb_type]
        if type_indexes:
            LOGGER.debug('{}Found {} limbs of type {}'.format(
                ind.nt(1), len(type_indexes), limb_type))
        for type_index in type_indexes:
            LOGGER.debug('{}- {}'.format(ind.nt(2), type_index))
        if type_indexes:
            if len(type_indexes) > 1:
                increment = type_indexes.index(global_index) + 1

        LOGGER.debug('{}increment: {}'.format(ind.nt(1), increment))
        return increment