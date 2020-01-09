import logging
from . import char, limb, limbs
from .ui import view
from supa.tools.lib.py_tools.pipe import tools


class Controller(object):
    """Controller Class."""

    def __init__(self, model):
        """Create a new Automonk Controller instance."""
        super(Controller, self).__init__()
        self.model = model
        self.view = view.AutomonkView(self)

        self.selected_limb_instance_index = None

    # Model Query methods #####################################################
    def get_asset(self):
        return tools.get_scene_info('asset')

    def get_chars(self):
        return self.model.chars

    def get_limb_types(self):
        return limbs._MEMBER_TYPES.keys()

    def check_limb_type(self, limb_instance):
        logger = logging.getLogger('check_limb_type')
        logger.setLevel(logging.INFO)
        logger.debug("Checking limb_instance '{}' ...".format(limb_instance))
        # logger.debug(
        #     "self.get_limb_types(): '{}' ...".format(self.get_limb_types()))
        # if limb_type in self.get_limb_types():
        #     logger.debug("limb_type '{}' is valid.".format(limb_type))
        #     return True
        # return False
        return issubclass(type(limb_instance), limb.Limb)

    # View control  methods ###################################################
    def fire_view(self):
        self.view.show()

    def create_char(self, char_name):
        logger = logging.getLogger('create_char')
        logger.setLevel(logging.INFO)
        if char_name in self.model.chars:
            logger.error(
                "A char named '{}' already exists".format(char_name))
            return False
        char_instance = char.Char(char_name)
        char_instance.create_root()
        self.selected_limb_instance_index = 0
        self.model.chars.append(char_name)
        self.model.chars_instances[char_name] = char_instance
        self.view._update_chars()

    def update_chars(self):
        self.view.update_new_limb_type_combo_box()

    def add_limb(self, new_limb_type):
        logger = logging.getLogger('add_limb')
        logger.setLevel(logging.INFO)

        logger.debug('new_limb_type: {}'.format(new_limb_type))
        if new_limb_type not in limbs._MEMBER_TYPES:
            raise RuntimeError('Invalid Limb Type {}'.format(new_limb_type))

        new_limb_object = limbs._MEMBER_TYPES.get(new_limb_type)
        logger.debug(
            'new_limb_object: {}'.format(new_limb_object))

        selected_char_instance = self.model.chars_instances.get(
            self.view.chars_combo_box.currentText())
        logger.debug(
            'selected_char_instance: {}'.format(selected_char_instance))

        graph = self.view.graph
        selected_limb_instance = graph.get_selected_limb_instances()[-1]
        logger.debug(
            'selected_limb_instance: {}'.format(selected_limb_instance))

        new_limb_object(selected_limb_instance)

        self.view.draw_char()

    def get_char_instance(self, char_name):
        return self.model.chars_instances.get(char_name)

    def set_current_limbs(self):
        selected_limbs = self.view.graph.get_selected_limb_instances()
        selected_limbs_name = []
        selected_limbs_color = []
        for selected_limb in selected_limbs:
            selected_limbs_name.append(selected_limb.get_limb_name())
            selected_limbs_color.append(selected_limb.get_color())
        self.view._set_current_limb(selected_limbs_name, selected_limbs_color)

    def parent_limb(self, child_limbs, parent_limb):
        logger = logging.getLogger('parent_limb')
        logger.setLevel(logging.DEBUG)
        for child_limb in child_limbs:
            logger.debug(
                "Reparenting child_limb '{}' to parent_limb '{}'...".format(
                    child_limb, parent_limb))
            child_limb.set_parent(parent_limb)
        # self.view.graph.draw_char()
        self.view.draw_char()
