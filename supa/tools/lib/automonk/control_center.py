import logging
from supa.tools.lib.py_tools.automonk import char
from supa.tools.lib.py_tools.automonk import limbs
from supa.tools.lib.py_tools.automonk import presets
from supa.tools.lib.py_tools.automonk import ui

reload(char)
reload(limbs)
reload(presets)
reload(ui)


class ControlCenter(object):
    def __init__(self):
        super(ControlCenter, self).__init__()

        self.logger = logging.getLogger('|')
        self.logger.setLevel(logging.DEBUG)

        # QComboBox's default value
        self.none_value = '-- None --'

        # Limb structure
        self.limbs_structures = ('biped', 'quadruped', 'insect', 'arachnid')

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
    def _init_logger(self, function_name):
        self.logging_basic_config = logging.basicConfig
        logger = logging.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(logging.INFO)
        return logger

    def _get_existing_character_names(self):
        logger = self._init_logger('_get_existing_character_names')
        logger.debug('Start...')
        logger.debug(
            "Get existing character_names from self.characters...")
        character_names = []
        for char_name, char_instance in self.characters:
            character_names.append(char_name)
        logger.debug("character_names: {}".format(character_names))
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
        '''
        Method that set selected_character attribute and updates
        Character Graph groupBox label accodringly
        '''
        logger = self._init_logger('_set_selected_character')
        logger.setLevel(logging.DEBUG)
        self.select_character_name = selected_character_name
        logger.debug(
            'self.select_character_name: {}'
            .format(self.select_character_name))
        for char_name, char_instance in self.characters:
            if char_name == selected_character_name:
                self.selected_character_instance = char_instance

        self.selected_character_instance = self._get_char_instance(
            selected_character_name)
        logger.debug(
            'self.selected_character_instance: {}'
            .format(self.selected_character_instance))
        if not self.selected_character_instance:
            logger.warning('No character_instance has been selected yet.')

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
        logger = self._init_logger('add_character')
        logger.debug(
            "Adding new character '{}' to self.characters..."
            .format(new_character_name))

        self.characters.append(
            (new_character_name, new_character_instance))
        logger.debug('self.characters:')
        for character in self.characters:
            logger.debug('  - {}'.format(character))

        self.selected_character_instance = new_character_instance

    def create_character(self):
        logger = self._init_logger('create_character')
        logger.debug("Getting new character's name...")
        new_character_name = self.ui_instance._get_new_character_name()
        logger.debug("new_character_name: {}".format(new_character_name))

        logger.debug("Creating new character instance...")
        new_character_instance = char.Char(new_character_name)
        logger.debug(
            "new_character_instance: {}".format(new_character_instance))

        logger.debug(
            "Adding Subscriber '{}' to new_character_instance..."
            .format(self.graph_instance))
        new_character_instance.add_subscriber(self.graph_instance)

        logger.debug("Creating root for new_character_instance...")
        new_character_instance.create_root()

        self.add_character(new_character_name, new_character_instance)
        logger.debug(
            "self.characters: {}".format(self.characters))
        logger.debug("Updating characters_combo_box with new character...")
        self.ui_instance._update_characters_combo_box(
            selected_item=new_character_name)
        self._set_selected_character(new_character_name)

    def create_guides(self):
        logger = self._init_logger('create_guides')
        logger.debug("Creating guides...")
        self.selected_character_instance.create_guides()

    def delete_guides(self):
        logger = self._init_logger('delete_guides')
        logger.debug("Deleting guides...")
        self.selected_character_instance.delete_guides()

    def create_controllers(self):
        logger = self._init_logger('create_controllers')
        logger.debug("Creating controllers...")
        self.selected_character_instance.create_controllers()

    def autorig_guides(self):
        logger = self._init_logger('autorig_guides')
        logger.debug("Autorigging guides...")
        self.selected_character_instance.autorig_guides()

    # def create_root(self):
    #     root_instance = limbs.Root(self.char_instance)
    #     return root_instance

    def add_spine(self):
        parent_limb_instance = self.selected_limb_instances[-1]
        logger = self._init_logger('add_spine')
        logger.debug(
            'Adding Spine Limb to self.selected_limb_instances[-1]...')
        logger.debug(
            "self.selected_limb_instances[-1]: '{}'"
            .format(self.selected_limb_instances[-1]))
        spine = limbs.Spine(parent_limb_instance)
        logger.debug('Spine limb created: {}'.format(spine))

        return spine

    def add_neck(self):
        parent_limb_instance = self.selected_limb_instances[-1]
        logger = self._init_logger('add_neck')
        logger.debug('Adding Neck Limb to self.selected_limb_instances[-1]...')
        logger.debug(
            "self.selected_limb_instances[-1]: '{}'"
            .format(self.selected_limb_instances[-1]))
        neck = limbs.Neck(parent_limb_instance)
        logger.debug('Neck limb created: {}'.format(neck))

        return neck

    def add_head(self):
        parent_limb_instance = self.selected_limb_instances[-1]
        logger = self._init_logger('add_head')
        logger.debug('Adding Neck Limb to self.selected_limb_instances[-1]...')
        logger.debug(
            "self.selected_limb_instances[-1]: '{}'"
            .format(self.selected_limb_instances[-1]))
        head = limbs.Head(parent_limb_instance)
        logger.debug('Neck limb created: {}'.format(head))

        return head

    def add_clavicle(self):
        parent_limb_instance = self.selected_limb_instances[-1]
        logger = self._init_logger('add_clavicle')
        logger.debug(
            'Adding Clavicle Limb to self.selected_limb_instances[-1]...')
        logger.debug(
            "self.selected_limb_instances[-1]: '{}'"
            .format(self.selected_limb_instances[-1]))
        clavicle = limbs.Clavicle(parent_limb_instance)
        logger.debug('Clavicle limb created: {}'.format(clavicle))

        return clavicle

    def add_arm(self):
        parent_limb_instance = self.selected_limb_instances[-1]
        logger = self._init_logger('add_arm')
        logger.debug('Adding Arm Limb to self.selected_limb_instances[-1]...')
        logger.debug(
            "self.selected_limb_instances[-1]: '{}'"
            .format(self.selected_limb_instances[-1]))
        arm = limbs.Arm(parent_limb_instance)
        logger.debug('Arm limb created: {}'.format(arm))

        return arm

    def add_hand(self):
        parent_limb_instance = self.selected_limb_instances[-1]
        logger = self._init_logger('add_hand')
        logger.debug('Adding Hand Limb to self.selected_limb_instances[-1]...')
        logger.debug(
            "self.selected_limb_instances[-1]: '{}'"
            .format(self.selected_limb_instances[-1]))
        hand = limbs.Hand(parent_limb_instance)
        logger.debug('Hand limb created: {}'.format(hand))

        return hand

    def add_leg(self):
        parent_limb_instance = self.selected_limb_instances[-1]
        logger = self._init_logger('add_leg')
        logger.debug('Adding Leg Limb to self.selected_limb_instances[-1]...')
        logger.debug(
            "self.selected_limb_instances[-1]: '{}'"
            .format(self.selected_limb_instances[-1]))
        leg = limbs.Leg(parent_limb_instance)
        logger.debug('Leg limb created: {}'.format(leg))

        return leg

    def add_foot(self):
        parent_limb_instance = self.selected_limb_instances[-1]
        logger = self._init_logger('add_foot')
        logger.debug('Adding Foot Limb to self.selected_limb_instances[-1]...')
        logger.debug(
            "self.selected_limb_instances[-1]: '{}'"
            .format(self.selected_limb_instances[-1]))
        foot = limbs.Foot(parent_limb_instance)
        logger.debug('Leg limb created: {}'.format(foot))

        return foot

    def delete_limb(self):
        logger = self._init_logger('delete_limb')
        logger.setLevel(logging.DEBUG)
        logger.debug(
            "Deleting Limb {}...".format(self.selected_graph_nodes[-1]))
        self.graph_instance.delete_limb_node(self.selected_graph_nodes[-1])

    def reparent_limb(self):
        logger = self._init_logger('reparent_limb')
        logger.setLevel(logging.DEBUG)
        logger.debug("Reparenting Limb...")

        if len(self.selected_limb_instances) < 2:
            return False

        parent_limb_instance = self.selected_limb_instances[-1]
        logger.debug('parent_limb_instance: {}'.format(parent_limb_instance))
        parent_graph_node = self.selected_graph_nodes[-1]
        logger.debug('parent_graph_node: {}'.format(parent_graph_node))

        children_limb_instances = self.selected_limb_instances[:-1]
        logger.debug(
            'children_limb_instances: {}'.format(children_limb_instances))
        children_graph_nodes = self.selected_graph_nodes[:-1]
        logger.debug(
            'children_graph_nodes: {}'.format(children_graph_nodes))
        for child_limb_instance, children_graph_node in \
                zip(children_limb_instances, children_graph_nodes):
            logger.debug(
                'Reparenting {} to {}...'
                .format(child_limb_instance, parent_limb_instance))
            child_limb_instance.reparent(parent_limb_instance)
            self.graph_instance.reparent(
                children_graph_node, parent_graph_node)
        return True

    def query_side(self):
        logger = self._init_logger('query_side')
        if not self.selected_limb_instances:
            logger.info('Please selected a node first.')
            return None
        side = self.selected_limb_instances[-1].get_side()
        logger.info('side: {}'.format(side))
        return side

    def query_parent(self):
        logger = self._init_logger('query_parent')
        if not self.selected_limb_instances:
            logger.info('Please selected a node first.')
            return None
        parent = self.selected_limb_instances[-1].get_parent()
        logger.info('parent: {}'.format(parent))
        return parent

    def query_segments(self):
        logger = self._init_logger('query_segments')
        if not self.selected_limb_instances:
            logger.info('Please selected a node first.')
            return None
        segments = self.selected_limb_instances[-1].get_segments()
        logger.info('segments: {}'.format(segments))
        return segments

    def query_selection(self):
        logger = self._init_logger('query_parent')
        if not self.selected_limb_instances:
            logger.info('No instance selected.')
        else:
            logger.info('selected_limb_instances:')
            for instance in self.selected_limb_instances:
                logger.info('    - {}'.format(instance))
        if not self.selected_graph_nodes:
            logger.info('No graph node selected.')
        else:
            logger.info('selected_graph_nodes:')
            for graph_node in self.selected_graph_nodes:
                logger.info('    - {}'.format(graph_node))

    def set_segments(self):
        segments_amount = 5
        for selected_limb_instance, selected_graph_node in \
                zip(self.selected_limb_instances, self.selected_graph_nodes):
            self.graph_instance.delete_limb_node(selected_graph_node)
            selected_limb_instance.set_segments(segments_amount)

    def load_controllers(self):
        logger = self.logger
        controllers_config = {}
        amount = len(controllers_config)
        logger.info(
            'Found {} controllers for character {}'
            .format(amount, self.selected_character_name))
        for controller, controller_config in controllers_config.iteritems():
            color = controller_config.get('color')
            logger.info('{} (color: {})'.format(controller, color))

            logger.info('self.graph_instance: {}'.format(self.graph_instance))

        self.graph_instance.draw_controllers(controllers_config)
