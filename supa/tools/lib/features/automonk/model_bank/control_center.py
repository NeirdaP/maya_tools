import logging

print 'control_center'


class ControlCenter(object):
    def __init__(self):
        super(ControlCenter, self).__init__()

        self.logger = logging.getLogger('|')
        self.logging.setLevel(logging.DEBUG)

        # QComboBox's default value
        self.none_value = '-- None --'

        self.grid_size = 200
        self.grid_step = 50

        self.node_width = 60
        self.node_height = 30

        # View instances Pointers
        self.ui_instance = None
        self.graph_instance = None
        self.graph_widget = None

        # Attributes
        self.characters = []
        self.selected_character_name = None
        # self.char_instance = None
        self.selected_character_instance = None
        self.selected_graph_nodes = None
        self.selected_limb_instances = None
        self.selected_limbs_structure = None

        self.add_character(self.none_value, None)

    # Private Methods
    def _get_existing_character_names(self):
        logging.debug('Start...')
        logging.debug(
            "Get existing character_names from self.characters...")
        character_names = []
        for char_name, char_instance in self.characters:
            character_names.append(char_name)
        logging.debug("character_names: {}".format(character_names))
        return character_names

    def _set_limbs_structure(self, structure_type):
        presets.set_limbs_structure(
            self.selected_character_instance, structure_type)

    def _get_char_instance(self, queried_char_name):
        for char_name, char_instance in self.characters:
            if char_name == queried_char_name:
                found_char_instance = char_instance
        return found_char_instance

    def _set_selected_character(self, selected_character_name):
        """
        Method that set selected_character attribute and updates
        Character Graph groupBox label accodringly.
        """
        self.select_character_name = selected_character_name
        logging.debug(
            'self.select_character_name: {}'
            .format(self.select_character_name))
        for char_name, char_instance in self.characters:
            if char_name == selected_character_name:
                self.selected_character_instance = char_instance

        self.selected_character_instance = self._get_char_instance(
            selected_character_name)
        logging.debug(
            'self.selected_character_instance: {}'
            .format(self.selected_character_instance))
        if not self.selected_character_instance:
            logging.warning('No character_instance has been selected yet.')

        self.graph_widget.setTitle(self.select_character_name)
        if self.select_character_name == self.none_value:
            self.graph_widget.setStyleSheet("color: darkorange;")
        else:
            self.graph_widget.setStyleSheet("color: lawngreen;")

        # self.graph.update_character(self.selected_character_instance)

    # Public Methods
    def launch_ui(self, parent=None):
        self.ui_instance = ui.AutomonkUi(self)
        self.ui_instance.run(dockable=True)

    # Add methods
    def add_character(self, new_character_name, new_character_instance):
        logging.debug(
            "Adding new character '{}' to self.characters..."
            .format(new_character_name))

        self.characters.append(
            (new_character_name, new_character_instance))
        logging.debug('self.characters:')
        for character in self.characters:
            logging.debug('  - {}'.format(character))

        self.selected_character_instance = new_character_instance

    def create_character(self):
        logging.debug("Getting new character's name...")
        new_character_name = self.ui_instance._get_new_character_name()
        logging.debug("new_character_name: {}".format(new_character_name))

        logging.debug("Creating new character instance...")
        new_character_instance = char.Char(new_character_name)
        logging.debug(
            "new_character_instance: {}".format(new_character_instance))

        logging.debug(
            "Adding Subscriber '{}' to new_character_instance..."
            .format(self.graph_instance))
        new_character_instance.add_subscriber(self.graph_instance)

        logging.debug("Creating root for new_character_instance...")
        new_character_instance.create_root()

        self.add_character(new_character_name, new_character_instance)
        logging.debug(
            "self.characters: {}".format(self.characters))
        logging.debug("Updating characters_combo_box with new character...")
        self.ui_instance._update_characters_combo_box(
            selected_item=new_character_name)
        self._set_selected_character(new_character_name)

    def create_guides(self):
        logging.debug("Creating guides...")
        self.selected_character_instance.create_guides()

    def delete_guides(self):
        logging.debug("Deleting guides...")
        self.selected_character_instance.delete_guides()

    def create_controllers(self):
        logging.debug("Creating controllers...")
        self.selected_character_instance.create_controllers()

    def autorig_guides(self):
        logging.debug("Autorigging guides...")
        self.selected_character_instance.autorig_guides()

    # def create_root(self):
    #     root_instance = limbs.Root(self.char_instance)
    #     return root_instance

    # def add_spine(self):
    #     parent_limb_instance = self.selected_limb_instances[-1]
    #     logging.debug(
    #         'Adding Spine Limb to self.selected_limb_instances[-1]...')
    #     logging.debug(
    #         "self.selected_limb_instances[-1]: '{}'"
    #         .format(self.selected_limb_instances[-1]))
    #     spine = limbs.Spine(parent_limb_instance)
    #     logging.debug('Spine limb created: {}'.format(spine))

    #     return spine

    # def add_neck(self):
    #     parent_limb_instance = self.selected_limb_instances[-1]
    #     logging.debug('Adding Neck Limb to self.selected_limb_instances[-1]...')
    #     logging.debug(
    #         "self.selected_limb_instances[-1]: '{}'"
    #         .format(self.selected_limb_instances[-1]))
    #     neck = limbs.Neck(parent_limb_instance)
    #     logging.debug('Neck limb created: {}'.format(neck))

    #     return neck

    # def add_head(self):
    #     parent_limb_instance = self.selected_limb_instances[-1]
    #     logging.debug('Adding Neck Limb to self.selected_limb_instances[-1]...')
    #     logging.debug(
    #         "self.selected_limb_instances[-1]: '{}'"
    #         .format(self.selected_limb_instances[-1]))
    #     head = limbs.Head(parent_limb_instance)
    #     logging.debug('Neck limb created: {}'.format(head))

    #     return head

    # def add_clavicle(self):
    #     parent_limb_instance = self.selected_limb_instances[-1]
    #     logging.debug(
    #         'Adding Clavicle Limb to self.selected_limb_instances[-1]...')
    #     logging.debug(
    #         "self.selected_limb_instances[-1]: '{}'"
    #         .format(self.selected_limb_instances[-1]))
    #     clavicle = limbs.Clavicle(parent_limb_instance)
    #     logging.debug('Clavicle limb created: {}'.format(clavicle))

    #     return clavicle

    # def add_arm(self):
    #     parent_limb_instance = self.selected_limb_instances[-1]
    #     logging.debug('Adding Arm Limb to self.selected_limb_instances[-1]...')
    #     logging.debug(
    #         "self.selected_limb_instances[-1]: '{}'"
    #         .format(self.selected_limb_instances[-1]))
    #     arm = limbs.Arm(parent_limb_instance)
    #     logging.debug('Arm limb created: {}'.format(arm))

    #     return arm

    # def add_hand(self):
    #     parent_limb_instance = self.selected_limb_instances[-1]
    #     logging.debug('Adding Hand Limb to self.selected_limb_instances[-1]...')
    #     logging.debug(
    #         "self.selected_limb_instances[-1]: '{}'"
    #         .format(self.selected_limb_instances[-1]))
    #     hand = limbs.Hand(parent_limb_instance)
    #     logging.debug('Hand limb created: {}'.format(hand))

    #     return hand

    # def add_leg(self):
    #     parent_limb_instance = self.selected_limb_instances[-1]
    #     logging.debug('Adding Leg Limb to self.selected_limb_instances[-1]...')
    #     logging.debug(
    #         "self.selected_limb_instances[-1]: '{}'"
    #         .format(self.selected_limb_instances[-1]))
    #     leg = limbs.Leg(parent_limb_instance)
    #     logging.debug('Leg limb created: {}'.format(leg))

    #     return leg

    # def add_foot(self):
    #     parent_limb_instance = self.selected_limb_instances[-1]
    #     logging.debug('Adding Foot Limb to self.selected_limb_instances[-1]...')
    #     logging.debug(
    #         "self.selected_limb_instances[-1]: '{}'"
    #         .format(self.selected_limb_instances[-1]))
    #     foot = limbs.Foot(parent_limb_instance)
    #     logging.debug('Leg limb created: {}'.format(foot))

    #     return foot

    def delete_limb(self):
        logging.debug(
            "Deleting Limb {}...".format(self.selected_graph_nodes[-1]))
        self.graph_instance.delete_limb_node(self.selected_graph_nodes[-1])

    def reparent_limb(self):
        logging.debug("Reparenting Limb...")

        if len(self.selected_limb_instances) < 2:
            return False

        parent_limb_instance = self.selected_limb_instances[-1]
        logging.debug('parent_limb_instance: {}'.format(parent_limb_instance))
        parent_graph_node = self.selected_graph_nodes[-1]
        logging.debug('parent_graph_node: {}'.format(parent_graph_node))

        children_limb_instances = self.selected_limb_instances[:-1]
        logging.debug(
            'children_limb_instances: {}'.format(children_limb_instances))
        children_graph_nodes = self.selected_graph_nodes[:-1]
        logging.debug(
            'children_graph_nodes: {}'.format(children_graph_nodes))
        for child_limb_instance, children_graph_node in \
                zip(children_limb_instances, children_graph_nodes):
            logging.debug(
                'Reparenting {} to {}...'
                .format(child_limb_instance, parent_limb_instance))
            child_limb_instance.reparent(parent_limb_instance)
            self.graph_instance.reparent(
                children_graph_node, parent_graph_node)
        return True

    def query_side(self):
        if not self.selected_limb_instances:
            logging.info('Please selected a node first.')
            return None
        side = self.selected_limb_instances[-1].get_side()
        logging.info('side: {}'.format(side))
        return side

    def query_parent(self):
        if not self.selected_limb_instances:
            logging.info('Please selected a node first.')
            return None
        parent = self.selected_limb_instances[-1].get_parent()
        logging.info('parent: {}'.format(parent))
        return parent

    def query_segments(self):
        if not self.selected_limb_instances:
            logging.info('Please selected a node first.')
            return None
        segments = self.selected_limb_instances[-1].get_segments()
        logging.info('segments: {}'.format(segments))
        return segments

    def query_selection(self):
        if not self.selected_limb_instances:
            logging.info('No instance selected.')
        else:
            logging.info('selected_limb_instances:')
            for instance in self.selected_limb_instances:
                logging.info('    - {}'.format(instance))
        if not self.selected_graph_nodes:
            logging.info('No graph node selected.')
        else:
            logging.info('selected_graph_nodes:')
            for graph_node in self.selected_graph_nodes:
                logging.info('    - {}'.format(graph_node))

    def set_segments(self):
        segments_amount = 5
        for selected_limb_instance, selected_graph_node in \
                zip(self.selected_limb_instances, self.selected_graph_nodes):
            self.graph_instance.delete_limb_node(selected_graph_node)
            selected_limb_instance.set_segments(segments_amount)

    def load_controllers(self):
        controllers_config = {}
        amount = len(controllers_config)
        logging.info(
            'Found {} controllers for character {}'
            .format(amount, self.selected_character_name))
        for controller, controller_config in controllers_config.iteritems():
            color = controller_config.get('color')
            logging.info('{} (color: {})'.format(controller, color))

            logging.info('self.graph_instance: {}'.format(self.graph_instance))

        self.graph_instance.draw_controllers(controllers_config)
