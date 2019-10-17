import os
import pprint
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.py_tools.maya import shapes, selection
from supa.tools.lib.py_tools.rigging import script_curve, shapes_lib_manager

# reload(dialogs)
# reload(shapes)
# reload(selection)
# reload(script_curve)
# reload(shapes_lib_manager)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

current_file_path = os.path.abspath(__file__)
LOGGER.debug('current_file_path: {}'.format(current_file_path))

current_file_path_parts = current_file_path.split(os.path.sep)
LOGGER.debug('current_file_path_parts: {}'.format(current_file_path_parts))

current_file_dir = os.path.sep.join(current_file_path_parts[:-1])
LOGGER.debug('current_file_dir: {}'.format(current_file_dir))

script_icon_path = os.path.join(
    current_file_dir, '_icons', 'generic',
    'script_icon.png')


class CurveScriptUi(QtWidgets.QGroupBox):
    def __init__(self, title='Curve Script', model=None, parent=None):

        super(CurveScriptUi, self).__init__(title, parent=parent)

        self.model = model

        self.events = {
            event: dict() for event in ['New Curve Script Stored', ]}

        # self.setCheckable(True)
        # self.clicked.connect(self._group_box_clicked)

        intermediate_layout = QtWidgets.QVBoxLayout()
        self.setLayout(intermediate_layout)

        self.visibility_widget = QtWidgets.QWidget()
        intermediate_layout.addWidget(self.visibility_widget)

        curve_script_layout = QtWidgets.QVBoxLayout()
        self.visibility_widget.setLayout(curve_script_layout)
        script_selected_curve_button = QtWidgets.QPushButton(
            'Script Selected Curve')
        script_pixmap = QtGui.QPixmap(script_icon_path)
        script_icon = QtGui.QIcon(script_pixmap)
        script_selected_curve_button.setIcon(script_icon)
        script_selected_curve_button.clicked.connect(
            self._script_selected_curve_button_clicked)
        curve_script_layout.addWidget(script_selected_curve_button)
        # ----------------------------------------------------------------------

        # ----------------------------------------------------------------------
        curve_script_buttons_layout = QtWidgets.QHBoxLayout()
        self.model.curve_scripts_line = QtWidgets.QLineEdit()
        self.model.curve_scripts_line.setReadOnly(True)
        self.model.curve_scripts_line.textChanged.connect(
            self._curve_script_line_text_changed)
        curve_script_layout.addWidget(self.model.curve_scripts_line)

        # ----------------------------------------------------------------------
        curve_script_grid_layout = QtWidgets.QGridLayout()
        curve_script_layout.addLayout(curve_script_grid_layout)

        # ----------------------------------------------------------------------
        store_curve_script_button = QtWidgets.QPushButton(
            "Store Curve Script")
        store_curve_script_button.clicked.connect(
            self._store_curve_script_button_clicked)
        curve_script_grid_layout.addWidget(store_curve_script_button, 0, 0)
        # ----------------------------------------------------------------------

        # ---------------------------------------------------------------------
        create_curve_from_script_button = QtWidgets.QPushButton(
            "Create Curve From Script")
        create_curve_from_script_button.clicked.connect(
            self._create_curve_from_script_button_clicked)
        curve_script_buttons_layout.addWidget(create_curve_from_script_button)
        curve_script_grid_layout.addWidget(
            create_curve_from_script_button, 0, 1)
        # ----------------------------------------------------------------------
        self._initialize()

    # Private callbacks
    def _update_curve_scripts_line(self):
        self.model.curve_scripts_line.setText(str(self.model.curve_scripts))

    def _group_box_clicked(self):
        self.visibility_widget.setVisible(self.isChecked())

    def _initialize(self):
        self._update_curve_scripts_line()
        # self.setChecked(False)
        # self._group_box_clicked()

    def _script_selected_curve_button_clicked(self):
        selected_items = selection.get_selected_items()
        if selected_items:
            item = selected_items[-1]
            self.model.curve_scripts = script_curve.get_curve_script(item)
            LOGGER.debug(
                'self.model.curve_scripts: {} (type: {})'
                .format(
                    self.model.curve_scripts, type(self.model.curve_scripts)))

        if self.model.curve_scripts:
            pprint.pprint(self.model.curve_scripts)
        self._update_curve_scripts_line()

    def _curve_script_line_text_changed(self, text):
        # self.model.curve_scripts = text
        logger = logging.getLogger('_curve_script_line_text_changed')
        logger.setLevel(logging.INFO)
        if logger.getEffectiveLevel() == logging.DEBUG:
            pprint.pprint(text)
        return

    def _store_curve_script_button_clicked(self):
        logger = logging.getLogger('_store_curve_script_button_clicked')
        logger.setLevel(logging.INFO)
        name_dialog = dialogs.NameInputDialog(parent=self)
        if name_dialog.exec_():
            shape_name = name_dialog.textValue()
            update = True
            if shapes_lib_manager.clashing_shape_definition(shape_name):
                update = False
                override_dialog = dialogs.ConfirmDialog(
                    'A shape nammed {} has already been declared into '
                    'shapes_lib. Do you want to override it?'
                    .format(shape_name))
                if override_dialog.exec_():
                    update = True

            if update:
                shapes_lib_manager.update_shapes_lib(
                    shape_name, self.model.curve_scripts)
                self.dispatch(
                    'New Curve Script Stored', 'A New curve scripts anmmed {}'
                    ' has been added'.format(shape_name))

    def _create_curve_from_script_button_clicked(self):
        curve_tools.build_curve(self.model.curve_scripts)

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
