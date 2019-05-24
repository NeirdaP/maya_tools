import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.ui.templates import dockable_ui
from supa.tools.lib.py_tools.automonk import graph
from supa.tools.lib.py_tools.automonk import picker
reload(dockable_ui)
reload(graph)
reload(picker)


class AutomonkUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'automonk_ui'

    def __init__(self, control_center, parent=None):

        self.control_center = control_center

        logger = logging.getLogger('|')
        logger.setLevel(logging.DEBUG)

        logger.debug('parent: {}'.format(parent))
        self.control_center = control_center
        logger.debug(
            'self.control_center: {}'.format(self.control_center))

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()

        super(AutomonkUi, self).__init__(parent)

        # Qt Interface
        self.setWindowTitle("Automonk")

        layout = QtWidgets.QVBoxLayout()

        # Character Select
        character_select_widget = QtWidgets.QWidget()
        select_layout = QtWidgets.QHBoxLayout()
        selected_character_label = QtWidgets.QLabel('Selected Character')
        character_combo_box = QtWidgets.QComboBox()
        create_character_button = QtWidgets.QPushButton('Create Character')
        select_layout.addWidget(selected_character_label)
        select_layout.addWidget(character_combo_box)
        select_layout.addWidget(create_character_button)
        character_select_widget.setLayout(select_layout)

        # Character Edit
        character_edit_widget = QtWidgets.QWidget()
        edit_layout = QtWidgets.QHBoxLayout()
        edit_layout.addWidget(self._create_control_widget())
        edit_layout.addWidget(self._create_graph_widget())

        character_edit_widget.setLayout(edit_layout)

        layout.addWidget(character_select_widget)
        layout.addWidget(character_edit_widget)

        self.setLayout(layout)

        # self._initialize()

    # Private methods ---------------------------------------------------------
    # def _initialize(self):
    #     self._update_characters_combo_box()
    #     self._update_limbs_structure_combo_box()

    # def _init_logger(self, function_name):
    #     self.logging_basic_config = logging.basicConfig
    #     logger = logging.getLogger(
    #         '{}.{}'.format(self.__class__, function_name))
    #     logger.setLevel(logging.INFO)
    #     return logger

    # def _get_user_input(self):
    #     logger = logging.getLogger('_get_user_input')
    #     user_input = None
    #     ok = False
    #     user_input, ok = QtWidgets.QInputDialog.getText(
    #         self,
    #         self.tr("QInputDialog().getText()"),
    #         self.tr("New Character name:"),
    #         QtWidgets.QLineEdit.Normal,
    #         '',
    #         ok)
    #     if ok and user_input:
    #         logger.info("user_input: {}".format(user_input))
    #     else:
    #         self.warning.debug("Name input was cancelled by user.")
    #     return user_input

    # def _display_message(self, message):
    #     logger = logging.getLogger('_display_message')
    #     logger.debug(message)
    #     msg_box = QtGui.QMessageBox()
    #     msg_box.addButton(QtGui.QMessageBox.Ok)
    #     msg_box.setWindowTitle('Error')
    #     msg_box.setText(message)
    #     msg_box.exec_()

    # # Update methods
    # def _update_characters_combo_box(self, selected_item=None):
    #     logger = logging.getLogger('_update_characters_combo_box')
    #     self.characters_combo_box.clear()
    #     for char_name, char_instance in self.control_center.characters:
    #         self.characters_combo_box.addItem(char_name)
    #     if selected_item:
    #         logger.debug(
    #             "Looking for char_name {}'s index' in "
    #             "self.characters_combo_box...".format(char_name))
    #         index = self.characters_combo_box.findText(char_name)
    #         logger.debug("index: {}".format(index))
    #         logger.debug(
    #             "Setting self.characters_combo_box's current item index to "
    #             "{}...".format(index))
    #         self.characters_combo_box.setCurrentIndex(index)

    # def _update_limbs_structure_combo_box(self):
    #     for limbs_structure in self.control_center.limbs_structures:
    #         self.limbs_structure_combo_box.addItem(limbs_structure)

    # # comboBox.activated callbacks
    # def _characters_combo_box_activated(self, text):
    #     logger = logging.getLogger('_characters_combo_box_activated')
    #     logger.debug(
    #         'self.characters: {}'.format(self.control_center.characters))
    #     self.control_center._set_selected_character(text)

    # # Create UI group box
    # def _create_character_manager_widget(self):
    #     widget = QtWidgets.QWidget()
    #     widget.setContentsMargins(0, 0, 0, 0)
    #     layout = QtWidgets.QVBoxLayout()
    #     layout.setContentsMargins(0, 0, 0, 0)

    #     combo_box_widget = QtWidgets.QWidget()
    #     combo_box_widget.setContentsMargins(0, 0, 0, 0)
    #     grid = QtWidgets.QGridLayout()
    #     grid.setContentsMargins(0, 0, 0, 0)
    #     character_label = QtWidgets.QLabel('Selected Character')
    #     self.characters_combo_box = QtWidgets.QComboBox()
    #     self.characters_combo_box.activated[unicode].connect(
    #         self._characters_combo_box_activated)

    #     grid.addWidget(character_label, 0, 0)
    #     grid.addWidget(self.characters_combo_box, 0, 1)

    #     combo_box_widget.setLayout(grid)

    #     layout.addWidget(combo_box_widget)

    #     widget.setLayout(layout)
    #     return widget

    # # Create Widget methods
    # def _create_control_widget(self):
    #     control_widget = QtWidgets.QWidget()
    #     control_widget.setContentsMargins(0, 0, 0, 0)
    #     control_layout = QtWidgets.QVBoxLayout()
    #     control_layout.setContentsMargins(0, 0, 0, 0)

    #     button_widget = QtWidgets.QWidget()
    #     button_widget.setContentsMargins(0, 0, 0, 0)
    #     button_layout = QtWidgets.QVBoxLayout()
    #     button_layout.setContentsMargins(0, 0, 0, 0)
    #     create_character_button = QtWidgets.QPushButton("Create Character")
    #     create_character_button.setStyleSheet(
    #         "color: black; background-color: lawngreen;")
    #     create_character_button.clicked.connect(
    #         self.control_center.create_character)
    #     button_layout.addWidget(create_character_button)
    #     button_widget.setLayout(button_layout)

    #     character_manager_widget = QtWidgets.QGroupBox('Character Manager')
    #     character_manager_layout = QtWidgets.QVBoxLayout()
    #     character_manager_layout.addWidget(
    #         self._create_character_manager_widget())
    #     character_manager_layout.addWidget(
    #         self._create_character_editor_interface_group_box())
    #     character_manager_layout.addWidget(
    #         self._create_character_querier_interface_group_box())
    #     character_manager_layout.addWidget(
    #         self._create_maya_node_creator_interface_group_box())
    #     character_manager_layout.addStretch(1)
    #     character_manager_widget.setLayout(character_manager_layout)

    #     control_layout.addWidget(button_widget)
    #     control_layout.addWidget(character_manager_widget)
    #     control_widget.setLayout(control_layout)
    #     return control_widget

    # def limbs_structure_combo_box_activated(self, text):
    #     logger = logging.getLogger('limbs_structure_combo_box_activated')
    #     logger.debug("text: {}".format(text))
    #     self.selected_limbs_structure = text
    #     logger.debug("structure_type: {}".format(text))
    #     self.control_center._set_limbs_structure(text)

    # def _create_graph_widget(self):
    #     self.control_center.graph_widget = QtWidgets.QGroupBox(
    #         self.control_center.none_value)
    #     graph_layout = QtWidgets.QVBoxLayout()
    #     self.control_center.graph_instance = graph.Graph(
    #         self.control_center, char_instance=None)
    #     graph_layout.addWidget(self.control_center.graph_instance)
    #     self.control_center.graph_widget.setLayout(graph_layout)
    #     return self.control_center.graph_widget

    # def _get_new_character_name(self):
    #     '''
    #     Function that ask the user to input a New Character name and returns it
    #     '''
    #     logger = logging.getLogger('_get_new_character_name')
    #     valid_name = 0
    #     while valid_name < 1:
    #         user_input = self._get_user_input()
    #         character_names = \
    #             self.control_center._get_existing_character_names()
    #         logger.debug(
    #             "Checking if '{}' is a valid name...".format(user_input))
    #         if user_input in character_names:
    #             valid_name = 0
    #             message = (
    #                 "A character nammed '{}' already exists.\n"
    #                 "Please choose another name."
    #                 .format(user_input)
    #             )
    #             self._display_message(message)
    #         elif not user_input:
    #             valid_name = 0
    #             message = (
    #                 "Given name was empty.\n"
    #                 "Please specify a non-empty character name."
    #                 .format(user_input)
    #             )
    #             self._display_message(message)
    #         else:
    #             valid_name = 1
    #             logger.debug(
    #                 "user_input is not among the already existing "
    #                 "character names and is a valid name."
    #             )
    #             logger.debug("user_input: {}".format(user_input))
    #             return user_input

    # def _create_character_editor_interface_group_box(self):

    #     self.edit_groupBox = QtWidgets.QGroupBox("Edit Structure")
    #     vbox = QtWidgets.QVBoxLayout()

    #     structure_preset_widget = QtWidgets.QWidget()
    #     grid = QtWidgets.QGridLayout()
    #     grid.setContentsMargins(0, 0, 0, 0)
    #     set_limbs_structure_preset_label = QtWidgets.QLabel('Set Preset')
    #     self.limbs_structure_combo_box = QtWidgets.QComboBox()
    #     self.limbs_structure_combo_box.activated[unicode].connect(
    #         self.limbs_structure_combo_box_activated)
    #     grid.addWidget(set_limbs_structure_preset_label, 0, 0)
    #     grid.addWidget(self.limbs_structure_combo_box, 0, 1)

    #     structure_preset_widget.setLayout(grid)
    #     vbox.addWidget(structure_preset_widget)

    #     center_buttons = [
    #         ("Add Head", 'lawngreen', self.control_center.add_head),
    #         ("Add Neck", 'yellow', self.control_center.add_neck),
    #         ("Add Spine", 'yellow', self.control_center.add_spine),
    #     ]
    #     line = 1
    #     for label, color, callback in center_buttons:
    #         button = QtWidgets.QPushButton(label)
    #         button.setStyleSheet("color: {}".format(color))
    #         button.clicked.connect(callback)
    #         grid.addWidget(button, line, 0)
    #         line += 1

    #     line = 1
    #     side_buttons = [
    #         (
    #             "Add Clavicle", 'cornflowerblue',
    #             self.control_center.add_clavicle),
    #         ("Add Arm", 'cornflowerblue', self.control_center.add_arm),
    #         ("Add Hand", 'cornflowerblue', self.control_center.add_hand),
    #         ("Add Leg", 'cornflowerblue', self.control_center.add_leg),
    #         ("Add Foot", 'cornflowerblue', self.control_center.add_foot),
    #     ]
    #     for label, color, callback in side_buttons:
    #         button = QtWidgets.QPushButton(label)
    #         button.setStyleSheet("color: {}".format(color))
    #         button.clicked.connect(callback)
    #         grid.addWidget(button, line, 1)
    #         line += 1

    #     # edit_structure_widget = QtWidgets.QWidget()
    #     # edit_structure_layout = QtWidgets.QVBoxLayout()
    #     # edit_structure_layout.setContentsMargins(0, 0, 0, 0)
    #     # edit_structure_widget.setLayout(edit_structure_layout)
    #     edit_buttons = [
    #         (
    #             "Reparent Limb", 'cornflowerblue',
    #             self.control_center.reparent_limb
    #         ),
    #         (
    #             "Delete Limb", 'darkorange',
    #             self.control_center.delete_limb
    #         ),
    #         ("Set Segments", 'yellow', self.control_center.set_segments),
    #     ]
    #     for label, color, callback in edit_buttons:
    #         button = QtWidgets.QPushButton(label)
    #         button.setStyleSheet("color: {}".format(color))
    #         button.clicked.connect(callback)
    #         grid.addWidget(button)

    #     vbox.addStretch(1)
    #     self.edit_groupBox.setLayout(vbox)
    #     return self.edit_groupBox

    # def _create_character_querier_interface_group_box(self):

    #     self.query_groupBox = QtWidgets.QGroupBox("Query")
    #     vbox = QtWidgets.QVBoxLayout()

    #     buttons = [
    #         ("Query Limb Side", 'yellow', self.control_center.query_side),
    #         ("Query Limb Parent", 'yellow', self.control_center.query_parent),
    #         ("Query Segments", 'yellow', self.control_center.query_segments),
    #         ("Query Selection", 'yellow', self.control_center.query_selection),
    #     ]
    #     for label, color, callback in buttons:
    #         button = QtWidgets.QPushButton(label)
    #         button.setStyleSheet("color: {};".format(color))
    #         button.clicked.connect(callback)
    #         vbox.addWidget(button)

    #     vbox.addStretch(1)
    #     self.query_groupBox.setLayout(vbox)
    #     return self.query_groupBox

    # def _create_maya_node_creator_interface_group_box(self):

    #     self.create_groupBox = QtWidgets.QGroupBox(
    #         "Create")
    #     vbox = QtWidgets.QVBoxLayout()

    #     buttons = [
    #         ("Create Guides", 'lawngreen', self.control_center.create_guides),
    #         ("Delete Guides", 'tomato', self.control_center.delete_guides),
    #         (
    #             "Create Controllers",
    #             'lawngreen', self.control_center.create_controllers
    #         ),
    #         ("Autorig Guides", 'yellow', self.control_center.autorig_guides),
    #     ]
    #     for label, color, callback in buttons:
    #         button = QtWidgets.QPushButton(label)
    #         button.setStyleSheet("color: {};".format(color))
    #         button.clicked.connect(callback)
    #         vbox.addWidget(button)

    #     vbox.addStretch(1)
    #     self.create_groupBox.setLayout(vbox)
    #     return self.create_groupBox
