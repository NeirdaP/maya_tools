from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.logging import LOGGER
from .limb import Limb


class Root(Limb):
    """
    Limb that defines the grounded center of the character (ideally at the
    origin of the World)
    """

    def __init__(self, naming_convention=DEFAULT_NAMING_CONVENTION):
        super(Root, self).__init__(parent=None)
        # self._character = character
        self._naming_convention = naming_convention
        self._limb_count = 0
        self._limb_types = []

    # @property
    # def character(self):
    #     return self._character

    @property
    def naming_convention(self):
        return self._naming_convention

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