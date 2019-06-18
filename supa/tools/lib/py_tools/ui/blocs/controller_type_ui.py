import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.rigging import curve_tools, shapes_lib_manager
from supa.tools.lib.py_tools.qt.templates import axis_combo_box
from supa.tools.lib.ressources import ressources_manager

reload(curve_tools)
reload(shapes_lib_manager)
reload(axis_combo_box)
reload(ressources_manager)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class ControllerTypeUi(QtWidgets.QWidget):
    def __init__(self, model=None, controller=None, parent=None):

        super(ControllerTypeUi, self).__init__(parent=parent)
        self.model = model
        self.controller = controller

        self.events = {
            event: dict() for event in ['Shape Type Changed', ]}

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        grid_layout = QtWidgets.QGridLayout()

        controller_type_label = QtWidgets.QLabel('Controller Type')

        # Shapes lib Combo Box ------------------------------------------------
        self.shapes_lib_combo_box = QtWidgets.QComboBox()
        self.shapes_lib_combo_box.activated[unicode].connect(
            self._shapes_lib_combo_box_activated)
        # ----------------------------------------------------------------------

        # Create Selected Curve Button ----------------------------------------
        create_shape_from_lib_button = QtWidgets.QPushButton(
            'Create Shape from Lib')
        create_shape_from_lib_button.clicked.connect(
            self._create_shape_from_lib_button_clicked)
        # ----------------------------------------------------------------------

        # Direction Axis Combo Box --------------------------------------------
        shape_direction_label = QtWidgets.QLabel('Shape Direction')

        self.dir_axis_combo_box = axis_combo_box.AxisComboBox()

        self.dir_axis_combo_box.currentIndexChanged[unicode].connect(
            self._direction_axis_combo_box_current_index_changed)
        # self.dir_axis_combo_box.setCurrentIndex(1)
        self.model.shape_direction = (0, 1, 0)
        # ----------------------------------------------------------------------

        grid_layout.addWidget(controller_type_label, 0, 0)
        grid_layout.addWidget(shape_direction_label, 0, 1)
        grid_layout.addWidget(self.shapes_lib_combo_box, 1, 0)
        grid_layout.addWidget(self.dir_axis_combo_box, 1, 1)

        layout.addLayout(grid_layout)
        layout.addWidget(create_shape_from_lib_button)
        layout.addStretch()

        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)
        logger.debug('Launching initialize()...')

        self.setLayout(layout)

        self.initialize()

    # Private Methods #########################################################
    # Update callbacks --------------------------------------------------------
    def _update_model_shapes_lib(self):
        logger = logging.getLogger('_update_model_shapes_lib')
        logger.setLevel(logging.INFO)
        logger.debug('Getting shapes_lib...')
        self.model.shapes_lib = shapes_lib_manager.get_shapes_lib()

    def _update_shapes_dicts(self):
        logger = logging.getLogger('_update_shapes_dicts')
        logger.setLevel(logging.INFO)
        logger.debug(
            'Updating from self.model.selected_shape: {}...'
            .format(self.model.selected_shape))
        if self.model.selected_shape not in self.model.shapes_lib:
            logger.warning(
                "self.model.selected_shape '{}' not in self.model.shapes_lib "
                "'{}'".format(
                    self.model.selected_shape, self.model.shapes_lib))
        self.model.shapes_dicts = self.model.shapes_lib.get(
            self.model.selected_shape, {})

        logger.debug(
            'Updated self.model.shapes_dicts to: {}'
            .format(self.model.shapes_dicts))

    def _update_shapes_lib_combo_box(self):
        logger = logging.getLogger('_update_shapes_lib_combo_box')
        logger.setLevel(logging.INFO)
        logger.debug('local(): {}'.format(locals()))

        self._update_model_shapes_lib()
        self.shapes_lib_combo_box.clear()
        self.model.sorted_shapes = sorted(self.model.shapes_lib)

        # Fill combo box with sorted_shapes
        for i, shape in enumerate(self.model.sorted_shapes):
            icon_path = ressources_manager.get_icon_path(shape)
            pixmap = QtGui.QPixmap(icon_path)
            logger.debug('Using icon_path: {}'.format(icon_path))
            icon = QtGui.QIcon(pixmap)
            self.shapes_lib_combo_box.addItem(icon, shape)

            # self.shapes_lib_combo_box.addItem(shape)

            if shape == self.model.selected_shape:
                self.model.selected_shape_index = i
            elif not self.model.selected_shape and not i:
                self.model.selected_shape_index = i
                self.model.selected_shape = shape

        self.shapes_lib_combo_box.setCurrentIndex(
            self.model.selected_shape_index)
        self._update_shapes_dicts()

    # Signal Callbacks --------------------------------------------------------
    def _shapes_lib_combo_box_activated(self, text):
        logger = logging.getLogger('_shapes_lib_combo_box_activated')
        logger.setLevel(logging.INFO)

        self.model.selected_shape = text
        logger.debug(
            'self.model.selected_shape: {}'.format(self.model.selected_shape))
        self._update_shapes_dicts()
        self.dispatch(
            'Shape Type Changed', 'selected_shape is now {}'.format(
                self.model.selected_shape))

    def _direction_axis_combo_box_current_index_changed(self, axis):
        logger = logging.getLogger(
            '_direction_axis_combo_box_current_index_changed')
        logger.setLevel(logging.INFO)

        self.model.shape_direction = self.dir_axis_combo_box.get_axis_vec()
        logger.debug(
            'self.model.shape_direction: {}'.format(
                self.model.shape_direction))

    # Button clicked callbacks ------------------------------------------------
    def _create_shape_from_lib_button_clicked(self):
        LOGGER.debug(
            'Building curve from self.model.shapes_dicts: {}'
            .format(self.model.shapes_dicts))
        curve_item = curve_tools.build_curve(
            {self.model.selected_shape: self.model.shapes_dicts},
            direction=self.model.shape_direction,
            scale=(1, 1, 1))
        LOGGER.debug('Created item: {}'.format(curve_item))

    # Public Methods ##########################################################
    def get_subscribers(self, event):
        return self.events[event]

    def set_a_curve_script_ui(self):
        logger = logging.getLogger('set_a_curve_script_ui')
        logger.setLevel(logging.INFO)

        if self.model.curve_script_ui:
            logger.debug(
                'self.model.curve_script_ui: {}'.format(
                    self.model.curve_script_ui))
            logger.debug(
                'Asking controller {} to register'.format(self.controller))

            self.controller.register(
                publisher=self.model.curve_script_ui,
                subscriber=self,
                event='New Curve Script Stored',
                callback=self._update_shapes_lib_combo_box)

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
            logger.debug('subscriber: {}'.format(subscriber))
            logger.debug('event: {}'.format(event))
            logger.debug('callback: {}'.format(callback))
            logger.debug('message: {}'.format(message))
            callback()

    def initialize(self):
        logger = logging.getLogger('initialize')
        logger.setLevel(logging.INFO)
        self._update_shapes_lib_combo_box()

        # self._shapes_lib_combo_box_activated(self.model.selected_shape_index)
        logger.debug(
            'self.model.selected_shape: {}'.format(self.model.selected_shape))
        logger.debug(
            'self.model.selected_shape_index: {}'
            .format(self.model.selected_shape_index))
        logger.debug(
            'self.model.shapes_lib: {}'.format(self.model.shapes_lib))
        if not self.model.selected_shape:
            self.model.selected_shape = sorted(self.model.shapes_lib)[0]
        logger.debug(
            'self.model.selected_shape: {}'.format(self.model.selected_shape))
        self._update_shapes_dicts()

        logger.debug(
            'self.model.shapes_dicts: {}'.format(self.model.shapes_dicts))

        self.dispatch('Shape Type Changed', '')
