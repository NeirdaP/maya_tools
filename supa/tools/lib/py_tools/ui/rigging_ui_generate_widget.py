import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.ui.blocs import create_from_loops_ui, generate_from_ffd_ui
from supa.tools.lib.py_tools.ui.blocs import generate_from_curve_ui as gen_from_curve_ui
from supa.tools.lib.py_tools.ui.blocs import rig_selected_ui, joints_ui, create_nulls_ui
from supa.tools.lib.py_tools.ui.blocs import update_shape_ui, rivets_ui, controller_type_ui


reload(ressources_manager)
reload(create_from_loops_ui)
reload(gen_from_curve_ui)
reload(generate_from_ffd_ui)
reload(rig_selected_ui)
reload(joints_ui)
reload(create_nulls_ui)
reload(update_shape_ui)
reload(rivets_ui)
reload(controller_type_ui)

SPACE = ' ' * 4
GENERATION_MODES = ['Component Loops', 'NURBs Curve', 'Ffd']
GENERATION_ICONES = ['loops', 'nurbsCurve', 'lattice']

ITEM_TYPES = ('locator', 'joint', 'transform', 'rivet')
TYPE_SUFFIXES = {
    'locator': 'loc',
    'joint': 'skin',
    'transform': 'null',
    'rivet': 'rivet'
}


class RiggingUiGenerateWidget(QtWidgets.QWidget):
    def __init__(self, model, controller, parent=None):
        super(RiggingUiGenerateWidget, self).__init__(parent=parent)

        self.model = model

        # Extend Model
        extra_models = (
            create_from_loops_ui.GenerateFromLoopsModel(),
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model)

        self.controller = controller

        self.events = {
            event: dict() for event in ['Item Type Changed', ]}

        logger = logging.getLogger('RiggingUiGenerateWidget')
        logger.setLevel(logging.INFO)

        # Main Layout #########################################################
        layout = QtWidgets.QHBoxLayout()

        # Generate Items ------------------------------------------------------
        generate_items_group_box = QtWidgets.QGroupBox('Generate Items')
        generate_items_layout = QtWidgets.QVBoxLayout()

        # Item Type Ui --------------------------------------------------------
        # self.model.item_type_ui = item_type_ui.ItemTypeUi(model=self.model)
        self.model.item_type_ui = QtWidgets.QWidget()
        # Qt Items
        item_type_layout = QtWidgets.QGridLayout()
        item_type_layout.setColumnMinimumWidth(1, 140)

        item_type_label = QtWidgets.QLabel('Item Type')
        self.base_name_label = QtWidgets.QLabel('base_name')
        self.base_name_label.setEnabled(False)
        suffix_label = QtWidgets.QLabel('suffix')

        self.item_type_combo_box = QtWidgets.QComboBox()
        i = 0
        for item_type in ITEM_TYPES:
            logger.debug('{}item_type: {}'.format(SPACE, item_type))

            icon_path = ressources_manager.get_icon_path(item_type)
            logger.debug('{}icon_path: {}'.format(SPACE * 2, icon_path))

            pixmap = QtGui.QPixmap(icon_path)
            icon = QtGui.QIcon(pixmap)
            self.item_type_combo_box.addItem(icon, item_type)
            i += 1
        self.item_type_combo_box.currentIndexChanged[unicode].connect(
            self._item_type_changed)

        self._base_name_line = QtWidgets.QLineEdit()
        self._base_name_line.textChanged.connect(
            self._base_name_line_text_changed)

        self._suffix_line = QtWidgets.QLineEdit()
        self._suffix_line.textChanged.connect(
            self._suffix_line_text_changed)

        item_type_layout.addWidget(item_type_label, 0, 0)
        item_type_layout.addWidget(self.base_name_label, 0, 1)
        item_type_layout.addWidget(suffix_label, 0, 2)
        item_type_layout.addWidget(self.item_type_combo_box, 1, 0)
        item_type_layout.addWidget(self._base_name_line, 1, 1)
        item_type_layout.addWidget(self._suffix_line, 1, 2)

        self.model.item_type_ui.setLayout(item_type_layout)
        # ---------------------------------------------------------------------

        simple_items_type_layout = QtWidgets.QVBoxLayout()

        generate_from_layout = QtWidgets.QVBoxLayout()

        generate_from_label = QtWidgets.QLabel('From: ')
        generate_from_label.setMaximumWidth(30)

        generate_from_combo_box = QtWidgets.QComboBox()
        generate_from_layout.addWidget(generate_from_label)
        generate_from_layout.addWidget(generate_from_combo_box)

        self.simple_items_widget = QtWidgets.QWidget()
        simple_items_type_layout.addLayout(generate_from_layout)
        self.simple_items_widget.setLayout(simple_items_type_layout)

        self.create_nulls_widget = create_nulls_ui.CreateNullsUi()

        generate_items_layout.addWidget(self.model.item_type_ui)
        generate_items_layout.addWidget(self.simple_items_widget)
        generate_items_layout.addWidget(self.create_nulls_widget)

        self.model.component_loops_widget = \
            create_from_loops_ui.CreateFromLoopsUi(
                model=self.model)
        self.model.nurbs_curve_widget = gen_from_curve_ui.GenerateFromCurveUi(
            model=self.model)
        self.model.ffd_widget = generate_from_ffd_ui.GenerateItemsFromFfdUi(
            model=self.model)

        self.generation_callbacks = {
            'Component Loops': self.model.component_loops_widget,
            'NURBs Curve': self.model.nurbs_curve_widget,
            'Ffd': self.model.ffd_widget
        }
        for i, mode in enumerate(GENERATION_MODES):
            widget = self.generation_callbacks.get(mode)
            icon_path = ressources_manager.get_icon_path(GENERATION_ICONES[i])
            pixmap = QtGui.QPixmap(icon_path)
            icon = QtGui.QIcon(pixmap)
            generate_from_combo_box.addItem(icon, mode)
            widget.setVisible(False)
            simple_items_type_layout.addWidget(widget)
        generate_from_combo_box.currentIndexChanged[unicode].connect(
            self.generate_from_combo_box_index_changed)
        generate_from_combo_box.setCurrentIndex(1)
        generate_from_combo_box.setCurrentIndex(0)

        # Rivets Group Widget -------------------------------------------------
        self.model.rivets_ui = rivets_ui.RivetsUi(
            model=self.model, controller=self.controller)
        # ----------------------------------------------------------------------

        # Joints Ui Widget ----------------------------------------------------
        self.model.joints_ui = joints_ui.JointsUi(model=self.model)
        # ----------------------------------------------------------------------

        generate_items_layout.addWidget(self.model.rivets_ui)
        generate_items_layout.addWidget(self.model.joints_ui)
        generate_items_layout.addStretch()

        generate_items_group_box.setLayout(generate_items_layout)
        # ---------------------------------------------------------------------

        # Add Controllers -----------------------------------------------------
        add_controllers_group_box = QtWidgets.QGroupBox('Add Controllers')
        controllers_layout = QtWidgets.QVBoxLayout()

        self.model.shape_manager_ui = \
            controller_type_ui.ControllerTypeUi(
                model=self.model, controller=self.controller)

        self.model.rig_selected_ui = rig_selected_ui.RigSelectedUi(
            model=self.model, controller=self.controller)

        self.model.update_shape_ui = update_shape_ui.UpdateShapeUi(
            model=self.model, controller=self.controller)

        controllers_layout.addWidget(self.model.shape_manager_ui)
        controllers_layout.addWidget(self.model.rig_selected_ui)
        controllers_layout.addWidget(self.model.update_shape_ui)
        controllers_layout.addStretch()

        add_controllers_group_box.setLayout(controllers_layout)
        # ---------------------------------------------------------------------

        center_layout = QtWidgets.QVBoxLayout()

        auto_rig_layout = QtWidgets.QVBoxLayout()

        auto_rig_label = QtWidgets.QLabel('Auto Rig\nNew Items')

        auto_rig_check_box = QtWidgets.QCheckBox()
        auto_rig_check_box.setChecked(self.model.auto_rig)
        auto_rig_check_box.stateChanged.connect(self._update_auto_rig)

        auto_rig_layout.addWidget(auto_rig_label)
        auto_rig_layout.addWidget(auto_rig_check_box)
        auto_rig_layout.addStretch()

        center_layout.addStretch()
        center_layout.addLayout(auto_rig_layout)
        center_layout.addStretch()

        layout.addWidget(generate_items_group_box)
        layout.addLayout(center_layout)
        layout.addWidget(add_controllers_group_box)
        # /////////////////////////////////////////////////////////////////////

        self.setLayout(layout)
        #######################################################################

        self._initialize()

    # Callbacks ###############################################################
    # Private Methods ---------------------------------------------------------
    def _initialize(self):
        self._update_base_name_line()
        self._update_suffix_from_type()
        self._update_item_type_combo_box()
        self.dispatch('Item Type Changed', '')

        self.model.shape_manager_ui.set_a_curve_script_ui()
        # self.model.rig_selected_ui.set_a_shape_manager_ui()
        # self.model.update_shape_ui.set_a_shape_manager_ui()
        self.model.rivets_ui.set_a_shape_manager_ui()

    def _update_auto_rig(self, state):
        self.model.auto_rig = state

    # Private Methods
    def _base_name_line_text_changed(self, text):
        logger = logging.getLogger('_base_name_line_text_changed')
        logger.setLevel(logging.INFO)
        self.model.base_name = text
        logger.debug("base_name is now: '{}'".format(self.model.base_name))
        if self.model.base_name:
            self.base_name_label.setEnabled(True)
        else:
            self.base_name_label.setEnabled(False)

    def _suffix_line_text_changed(self, text):
        logger = logging.getLogger('_suffix_line_text_changed')
        logger.setLevel(logging.INFO)
        self.model.suffix = text
        logger.debug("suffix is now: '{}'".format(self.model.suffix))

    def _update_base_name_line(self):
        self._base_name_line.setText(self.model.base_name)

    def _update_suffix_from_type(self):
        self.model.suffix = TYPE_SUFFIXES.get(self.model.item_type, '')
        self._suffix_line.setText(self.model.suffix)

    def _update_item_type_combo_box(self):
        type_index = ITEM_TYPES.index(self.model.item_type)
        self.item_type_combo_box.setCurrentIndex(type_index)

    def _item_type_changed(self, item_type):
        logger = logging.getLogger('_item_type_changed')
        logger.setLevel(logging.INFO)
        self.model.item_type = item_type
        logger.debug("item type is now: '{}'".format(self.model.item_type))
        self._update_suffix_from_type()
        if self.model.item_type == 'rivet':
            self.model.rivets_ui.setVisible(True)
            self.model.joints_ui.setVisible(False)
            self.simple_items_widget.setVisible(False)
        else:
            self.model.rivets_ui.setVisible(False)
            self.simple_items_widget.setVisible(True)
            if self.model.item_type == 'joint':
                self.model.joints_ui.setVisible(True)
            else:
                self.model.joints_ui.setVisible(False)
        self.dispatch('Item Type Changed', '')

    def get_subscribers(self, event):
        return self.events[event]

    def register(self, event, who, callback=None):
        logger = logging.getLogger('register')
        logger.setLevel(logging.INFO)

        logger.debug(
            'registering object {} as a subscriber for event {} with callback'
            ' {}'.format(who, event, callback))
        if callback is None:
            callback = getattr(who, 'update')
        self.get_subscribers(event)[who] = callback

    def unregister(self, event, who):
        del self.get_subscribers(event)[who]

    def dispatch(self, event, message):
        logger = logging.getLogger('dispatch')
        logger.setLevel(logging.INFO)

        for subscriber, callback in self.get_subscribers(event).items():
            logger.debug('event: {}'.format(event))
            logger.debug('subscriber: {}'.format(subscriber))
            logger.debug('callback: {}'.format(callback))
            callback()

    # Public Methods ----------------------------------------------------------
    def update(self, message):
        print('{} got message "{}"'.format('rigging_ui', message))

    def generate_from_combo_box_index_changed(self, current_mode):
        logger = logging.getLogger('generate_from_combo_box_index_changed')
        logger.setLevel(logging.INFO)
        logger.debug('current_mode: {}'.format(current_mode))
        for mode, widget in self.generation_callbacks.iteritems():
            logger.debug('{}widget: {}'.format(SPACE, widget))

            get_widget = self.generation_callbacks.get(current_mode)
            logger.debug('{}get_widget: {}'.format(SPACE, get_widget))
            if widget is get_widget:
                widget.setVisible(True)
            else:
                widget.setVisible(False)
                logger.debug(
                    '{}isVisible: {}'.format(SPACE * 2, widget.isVisible()))
