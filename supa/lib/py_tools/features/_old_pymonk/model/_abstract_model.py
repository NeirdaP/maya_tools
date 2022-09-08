from smks_core.logging import LOGGER
from .builder import Builder
from .char import Char
from supa.lib.py_tools.features.pymonk.model.abstract_limb import Limb
# from supa.lib.py_tools.features.pymonk.model.limbs.abstract_limb import lib
from . import limbs
from .char_config import CharConfig
from .presets import PRESETS
from .presets import PRESETS_LIST

"""pymonk package."""
print(('[package] {}'.format(__name__)))

print(('Limb: {}'.format(Limb)))


class Model(object):

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    @staticmethod
    def get_limb_parent(limb_instance):
        # if not issubclass(type(limb_instance), Limb):
        if not isinstance(limb_instance, Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        return limb_instance.parent

    @staticmethod
    def get_limb_color(limb_instance):
        # if not issubclass(type(limb_instance), Limb):
        if not isinstance(limb_instance, Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        return limb_instance.color

    @staticmethod
    def get_limb_name(limb_instance):
        # if not issubclass(type(limb_instance), Limb):
        if not isinstance(limb_instance, Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        limb_name = limb_instance.name
        LOGGER.debug('Returning {} limb_name: {}'.format(
            limb_instance, limb_name))
        return limb_name

    @staticmethod
    def get_limb_segments(limb_instance):
        # if not issubclass(type(limb_instance), Limb):
        if not isinstance(limb_instance, Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        return limb_instance.segments

    @staticmethod
    def get_limb_children(limb_instance):
        # if not issubclass(type(limb_instance), Limb):
        if not isinstance(limb_instance, Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        return limb_instance.children

    @staticmethod
    def config(char_instance):
        """Print Character's config Dict"""
        LOGGER.debug('char_instance: {}'.format(char_instance))
        hierarchy_dict = char_instance.config
        LOGGER.debug('hierarchy_dict: {}'.format(hierarchy_dict))
        return hierarchy_dict

    @staticmethod
    def delete_limb(limb_instance):
        limb_instance.delete()

    @staticmethod
    def apply_hierarchy_config(char_instance, hierarchy_config):
        char_instance.set_config(hierarchy_config)

    @staticmethod
    def get_preset_config(preset):
        return CharConfig(PRESETS.get(preset, {}))

    # @staticmethod
    # def check_limb_type(limb_instance):
    #     """
    #     Return True is the provided limb_instance is a descendant of class
    #     Limb and False otherwise.
    #     """
    #     LOGGER.debug("Checking limb_instance '{}' ...".format(
    #         limb_instance))
    #     return issubclass(type(limb_instance), Limb)

    @staticmethod
    def set_limb_type(_type):
        """Set Limb segments Value"""
        LOGGER.debug("Setting new limb type '{}'...".format(_type))
        raise RuntimeError('not implemented yet.')

    @staticmethod
    def add_limb(parent_limb_instance, new_limb_type):
        """
        Add a new limb of provided 'new_limb_type', to the provided
        'parent_limb_instance'.
        """
        LOGGER.debug('parent_limb_instance: {}'.format(parent_limb_instance))
        LOGGER.debug('new_limb_type: {}'.format(new_limb_type))

        if not limbs.is_valid_type(new_limb_type):
            raise RuntimeError('Invalid Limb Type {}'.format(new_limb_type))

        new_limb_class = lib.get('LIMB_TYPES').get(new_limb_type)
        LOGGER.debug('new_limb_class: {}'.format(new_limb_class))

        new_limb_instance = new_limb_class(parent_limb_instance)
        LOGGER.debug('new_limb_instance: {}'.format(new_limb_instance))

    @staticmethod
    def parent_limbs(child_limbs, parent_limb):
        """Parent children_limbs to parent_limb."""
        for child_limb in child_limbs:
            LOGGER.debug(
                "Reparenting child_limb '{}' to parent_limb '{}'...".format(
                    child_limb, parent_limb))
            child_limb.set_parent(parent_limb)

    @staticmethod
    def print_char_dict(char_instance):
        """Print Character's config dict"""
        LOGGER.debug('char_instance: {}'.format(char_instance))
        return char_instance.config

    @staticmethod
    def get_limb_ancestors(limb_instance):
        """Get given limb's ancestors."""
        return limb_instance.ancestors

    #          ___
    # | |\ | |  |
    # | | \| |  |
    #
    def __init__(self):
        super(Model, self).__init__()

        self.builder = Builder()

        # Properties
        self._chars = []
        self._chars_instances = {}
        self._limb_types = limbs.get_limb_types()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def presets(self):
        return list(PRESETS_LIST)

    @property
    def chars(self):
        return self._chars

    @property
    def chars_instances(self):
        return self._chars_instances

    @property
    def limb_types(self):
        """Return registered limb_types."""
        return self._limb_types

    @property
    def buffered_graph_config(self):
        """Return a node position dict from buffer item."""
        return self.builder.graph_config

    @buffered_graph_config.setter
    def buffered_graph_config(self, position_dict):
        self.builder.graph_config = position_dict

    @property
    def buffered_hierarchy_config(self):
        """Return a hierarchy dict from buffer item."""
        return self.builder.hierarchy_config

    @buffered_hierarchy_config.setter
    def buffered_hierarchy_config(self, hierarchy_config):
        self.builder.hierarchy_config = hierarchy_config

    #  __        __          __
    # |__) |  | |__) |    | /  `
    # |    \__/ |__) |___ | \__,
    #
    def create_char(self, char_name):
        """Create a new char instance and add it to self.char_instances."""
        if char_name in self.chars:
            raise NameError("Name '{}' is already used!".format(char_name))
        char_instance = Char(char_name)
        char_instance.create_root()
        self.selected_limb_instance_index = 0
        self.chars.append(char_name)
        self.chars_instances[char_name] = char_instance

    def get_selected_char_instance(self, selected_char_name):
        return self.chars_instances.get(selected_char_name)

    def create_guides(
            self, char_instance, limbs_positions_dict, limbs_2d_size):
        char_instance.set_limbs_2d_positions(limbs_positions_dict)
        char_instance.set_limbs_2d_size(limbs_2d_size)
        char_instance.create_guides()

    def create_base_joints(
            self, char_instance, limbs_positions_dict, limbs_2d_size):
        char_instance.set_limbs_2d_positions(limbs_positions_dict)
        char_instance.set_limbs_2d_size(limbs_2d_size)
        char_instance.create_base_joints()

    def create_skin_joints(
            self, char_instance, limbs_positions_dict, limbs_2d_size):
        char_instance.set_limbs_2d_positions(limbs_positions_dict)
        char_instance.set_limbs_2d_size(limbs_2d_size)
        char_instance.create_skin_joints()

    def create_controllers(
            self, char_instance, limbs_positions_dict, limbs_2d_size):
        char_instance.set_limbs_2d_positions(limbs_positions_dict)
        char_instance.set_limbs_2d_size(limbs_2d_size)
        char_instance.create_controllers()

    def build_rig(self, char_instance):
        """Build Rig."""
        char_instance.build_rig()
        # LOGGER.debug("Building character '{}'...".format(char_instance.name))
        # LOGGER.debug('{}char_instance: {}'.format(SPACE, char_instance))
        # l_builder = limb_builder.LimbBuilder(char_instance)
        # l_builder.build()
