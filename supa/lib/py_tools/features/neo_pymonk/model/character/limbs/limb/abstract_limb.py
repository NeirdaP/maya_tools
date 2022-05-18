from . import limb_loc
from . import limb_builder
from .graph_limb import GraphLimb
from smks_core.logging import LOGGER


class AbstractLimb(object):

    """
    Object that holds the mandatory behavior of a limb
    - Can be parented to a parent_limb
    - Can query the Root for global data (naming_convention, etc...)
    """
    @classmethod
    def _get_type(cls):
        return cls.__name__

    def __init__(self, parent_loc):
        super(AbstractLimb, self).__init__()
        self._parent_loc = parent_loc
        # self._parent = parent

        # Mandatory attributes to create the limb_loc
        self._limb_loc = None
        self._type = self._get_type()
        self._side = None

        if parent_loc is None:
            parent = None

        if parent:
            self.root.get_increment(self)
            self.set_parent(parent)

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
        if self._limb_loc:
            return self.limb_loc.get_value('type')
        return self._type

    @property
    def side(self):
        if self.limb_loc:
            return self.limb_loc.get_value('side')
        return self._side

    @property
    def global_index(self):
        return self.limb_loc.get_value('global_index')

    @property
    def increment(self):
        return self.character.get_increment(
            limb_type=self.type, global_index=self.global_index)

    @property
    def name(self):
        return self.naming_convention.get_name(
            core_name=self.type.lower(),
            item_type='limb',
            side=self.side,
            extra_part=''
        )

    def set_limb_loc(self):
        """

        :return:
        """
        LOGGER.info('self.name: {}'.format(self.name))
        # Create a new limb_loc
        self._limb_loc = limb_loc.create_new_limb_loc(self.name)
        self.limb_loc.set_value('type', self._get_type())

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