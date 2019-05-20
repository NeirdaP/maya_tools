import logging
from supa.tools.lib.py_tools.automonk import char, limb, limbs
from supa.tools.lib.py_tools.automonk.ui import view
reload(view)
reload(char)
reload(limb)
reload(limbs)


class Controller(object):
    def __init__(self, model):
        super(Controller, self).__init__()
        self.model = model
        self.view = view.AutomonkView(self)

        self.selected_limb_instance_index = None

    # Model Query methods #####################################################
    def get_characters(self):
        return self.model.characters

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

    def create_character(self, character_name):
        logger = logging.getLogger('create_character')
        logger.setLevel(logging.INFO)
        if character_name in self.model.characters:
            logger.error(
                "A character named '{}' already exists".format(character_name))
            return False
        char_instance = char.Char(character_name)
        char_instance.create_root()
        self.selected_limb_instance_index = 0
        self.model.characters.append(character_name)
        self.model.characters_instances[character_name] = char_instance
        self.view.update_characters_combo_box()

    def update_characters(self):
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

        selected_char_instance = self.model.characters_instances.get(
            self.view.characters_combo_box.currentText())
        logger.debug(
            'selected_char_instance: {}'.format(selected_char_instance))

        graph = self.view.graph
        selected_limb_instance = graph.get_selected_limb_instances()[-1]
        logger.debug(
            'selected_limb_instance: {}'.format(selected_limb_instance))

        new_limb_object(selected_limb_instance)

        self.view.draw_character()

    def get_character_instance(self, character_name):
        return self.model.characters_instances.get(character_name)

    def set_selected_limbs(self):
        selected_limbs = self.view.graph.get_selected_limb_instances()
        selected_limbs_name = []
        selected_limbs_color = []
        for selected_limb in selected_limbs:
            selected_limbs_name.append(selected_limb.get_limb_name())
            selected_limbs_color.append(selected_limb.get_color())
        self.view.set_selected_limbs(selected_limbs_name, selected_limbs_color)

    def parent_limb(self, child_limbs, parent_limb):
        logger = logging.getLogger('parent_limb')
        logger.setLevel(logging.DEBUG)
        for child_limb in child_limbs:
            logger.debug(
                "Reparenting child_limb '{}' to parent_limb '{}'...".format(
                    child_limb, parent_limb))
            child_limb.set_parent(parent_limb)
        self.view.graph.draw_character()
