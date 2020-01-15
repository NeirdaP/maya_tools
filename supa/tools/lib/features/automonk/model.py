import logging
from .model_bank import char, limb, limbs
print 'automonk.model module.'


class Model(object):
    def __init__(self):
        super(Model, self).__init__()
        self._chars = []
        self._chars_instances = {}

    @property
    def chars(self):
        return self._chars

    @property
    def chars_instances(self):
        return self._chars_instances

    def create_char(self, char_name):
        if char_name in self.chars:
            logging.error(
                "A char named '{}' already exists".format(char_name))
            return False
        char_instance = char.Char(char_name)
        char_instance.create_root()
        self.selected_limb_instance_index = 0
        self.chars.append(char_name)
        self.chars_instances[char_name] = char_instance

    def get_limb_types(self):
        return limbs.get_limb_types()

    def check_limb_type(self, limb_instance):
        logging.debug("Checking limb_instance '{}' ...".format(limb_instance))
        # logging.debug(
        #     "self.get_limb_types(): '{}' ...".format(self.get_limb_types()))
        # if limb_type in self.get_limb_types():
        #     logging.debug("limb_type '{}' is valid.".format(limb_type))
        #     return True
        # return False
        return issubclass(type(limb_instance), limb.Limb)

    def set_limb_type(self, _type):
        """
        Set Limb segments Value
        """
        pass

    def add_limb(self, selected_limb_instance, new_limb_type):
        """
        Add a new limb child, of selected type, to the last selected limb
        in the graph view
        """
        logging.debug('selected_limb_instance: {}'.format(
            selected_limb_instance))
        logging.debug('new_limb_type: {}'.format(new_limb_type))

        if not limbs.is_valid_type(new_limb_type):
            raise RuntimeError('Invalid Limb Type {}'.format(new_limb_type))

        new_limb_class = limbs._MEMBER_TYPES.get(new_limb_type)
        logging.debug('new_limb_class: {}'.format(new_limb_class))

        new_limb_instance = new_limb_class(selected_limb_instance)
        logging.debug('new_limb_instance: {}'.format(new_limb_instance))

    def parent_limbs(self, child_limbs, parent_limb):
        """Parent children_limbs to parent_limb."""
        for child_limb in child_limbs:
            logging.debug(
                "Reparenting child_limb '{}' to parent_limb '{}'...".format(
                    child_limb, parent_limb))
            child_limb.set_parent(parent_limb)

    def print_char_dict(self, char_name):
        """Print Character's config Dict"""
        logging.info('selected_char_name: {}'.format(char_name))
