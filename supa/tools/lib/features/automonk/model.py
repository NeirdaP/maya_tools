import logging
from .model_bank import char, lib, limb, limbs, presets

print '(module) {}'.format(__name__)


class Model(object):
    @staticmethod
    def get_limb_parent(limb_instance):
        if not issubclass(type(limb_instance), limb.Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        return limb_instance.parent

    @staticmethod
    def get_limb_color(limb_instance):
        if not issubclass(type(limb_instance), limb.Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        return limb_instance.color

    @staticmethod
    def get_limb_name(limb_instance):
        if not issubclass(type(limb_instance), limb.Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        limb_name = limb_instance.name
        logging.debug('Returning {} limb_name: {}'.format(
            limb_instance, limb_name))
        return limb_name

    @staticmethod
    def get_limb_segments(limb_instance):
        if not issubclass(type(limb_instance), limb.Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        return limb_instance.segments

    @staticmethod
    def get_limb_children(limb_instance):
        if not issubclass(type(limb_instance), limb.Limb):
            raise TypeError(
                "Given limb input '{}' is not a limb instance".format(
                    limb_instance))
        return limb_instance.children

    @staticmethod
    def config(char_instance):
        """Print Character's config Dict"""
        logging.debug('char_instance: {}'.format(char_instance))
        hierarchy_dict = char_instance.config
        logging.debug('hierarchy_dict: {}'.format(hierarchy_dict))
        return hierarchy_dict

    def __init__(self):
        super(Model, self).__init__()
        self._chars = []
        self._chars_instances = {}
        self._limb_types = limbs.get_limb_types()

    @property
    def chars(self):
        return self._chars

    @property
    def chars_instances(self):
        return self._chars_instances

    @property
    def limb_types(self):
        return self._limb_types

    def create_char(self, char_name):
        """Create a new char instance and add it to self.char_instances."""
        if char_name in self.chars:
            raise NameError("Name '{}' is already used!".format(char_name))
        char_instance = char.Char(char_name)
        char_instance.create_root()
        self.selected_limb_instance_index = 0
        self.chars.append(char_name)
        self.chars_instances[char_name] = char_instance

    def check_limb_type(self, limb_instance):
        """
        Return True is the provided limb_instance is a descendant of class Limb
        and False otherwise.
        """
        logging.debug("Checking limb_instance '{}' ...".format(limb_instance))
        return issubclass(type(limb_instance), limb.Limb)

    def set_limb_type(self, _type):
        """Set Limb segments Value"""
        logging.debug("Setting new limb type '{}'...".format(_type))
        raise RuntimeError('not implemented yet.')

    def add_limb(self, parent_limb_instance, new_limb_type):
        """
        Add a new limb of provided 'new_limb_type', to the provided
        'parent_limb_instance'.
        """
        logging.debug('parent_limb_instance: {}'.format(parent_limb_instance))
        logging.debug('new_limb_type: {}'.format(new_limb_type))

        if not limbs.is_valid_type(new_limb_type):
            raise RuntimeError('Invalid Limb Type {}'.format(new_limb_type))

        new_limb_class = lib.LIMB_TYPES.get(new_limb_type)
        logging.debug('new_limb_class: {}'.format(new_limb_class))

        new_limb_instance = new_limb_class(parent_limb_instance)
        logging.debug('new_limb_instance: {}'.format(new_limb_instance))

    def parent_limbs(self, child_limbs, parent_limb):
        """Parent children_limbs to parent_limb."""
        for child_limb in child_limbs:
            logging.debug(
                "Reparenting child_limb '{}' to parent_limb '{}'...".format(
                    child_limb, parent_limb))
            child_limb.set_parent(parent_limb)

    def print_char_dict(self, char_instance):
        """Print Character's config dict"""
        logging.debug('char_instance: {}'.format(char_instance))
        return char_instance.config

    def get_preset_config(self, preset):
        return presets.PRESETS.get(preset, {})

    def apply_hierarchy_config(self, char_instance, hierarchy_config):
        char_instance.set_config(hierarchy_config)
