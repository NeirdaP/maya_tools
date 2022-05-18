from . import limb_loc
from . import limb_builder
from .graph_limb import GraphLimb


class AbstractLimb(object):

    """
    Object that holds the mandatory behavior of a limb
    - Can be parented to a parent_limb
    - Can query the Root for global data (naming_convention, etc...)
    """
    @classmethod
    def _get_type(cls):
        return cls.__name__

    def __init__(self, character, parent=None):
        super(AbstractLimb, self).__init__()
        self._character = character
        self._limb_loc = limb_loc.create_new_limb_loc(self.name)
        self.limb_loc.set_value('type', self._get_type())
        self.set_parent(parent)
        self.character.register_limb(self)

    @property
    def character(self):
        return self._character

    @property
    def limb_loc(self):
        return self._limb_loc

    @property
    def type(self):
        """
        :return: Limb type
        """
        return self.limb_loc.get_value('type')

    @property
    def global_index(self):
        return self.limb_loc.get_value('global_index')

    @property
    def increment(self):
        return self.character.get_increment(
            limb_type=self.type, global_index=self.global_index)

    @property
    def side(self):
        return self.limb_loc.get_value('side')

    @property
    def name(self):
        return self.naming_convention.get_name(
            core_name=self.type.lower(),
            item_type='limb',
            side=self.side,
            extra_part=''
        )

    def set_parent(self, parent):
        """Set object's new parent."""
        parent_limb_loc = parent.limb_loc
        LOGGER.info('parent_limb_loc: {}'.format(parent_limb_loc))
        if not parent_limb_loc:
            raise NameError('Expected a parent_limb_loc, got {}'.format(
                parent_limb_loc))
        limb_builder.parent(self.limb_loc, parent_limb_loc)

    def set_global_index(self, global_index):
        self.limb_loc.set_value('global_index', global_index)

    @property
    def naming_convention(self):
        return self.character.naming_convention

    @property
    def children(self):
        """Return object's direct children."""
        return self._children