"""Curve Script Ui Module."""
from qtpy import QtWidgets

from smks_core.logging import LOGGER

from smks_core.utils.python.properties import model_property

from supa.lib.py_tools.exceptions import NoControllerError

from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.smart_widgets import SmartButton


class CurveScriptUi(QtWidgets.QGroupBox):
    """Curve Script Ui Class."""

    def __init__(self, title='Curve Script', parent=None):
        """Constructor."""
        super(CurveScriptUi, self).__init__(title, parent=parent)

        self._controller = None

        self.events = {event: dict() for event in ['New Curve Script Stored', ]}

        intermediate_layout = QtWidgets.QVBoxLayout()
        self.setLayout(intermediate_layout)

        self.visibility_widget = QtWidgets.QWidget()
        intermediate_layout.addWidget(self.visibility_widget)

        curve_script_layout = QtWidgets.QVBoxLayout()
        self.visibility_widget.setLayout(curve_script_layout)

        self.script_selected_curve_btn = sw.SmartButton(icon=sw.SmartIcon('list'))
        curve_script_layout.addWidget(self.script_selected_curve_btn)
        # ----------------------------------------------------------------------

        # ----------------------------------------------------------------------
        curve_script_buttons_layout = QtWidgets.QHBoxLayout()
        self.curve_scripts_line = QtWidgets.QLineEdit()
        self.curve_scripts_line.setReadOnly(True)
        self.curve_scripts_line.textChanged.connect(
            self._curve_script_line_text_changed)
        curve_script_layout.addWidget(self.curve_scripts_line)

        # ----------------------------------------------------------------------
        curve_script_grid_layout = QtWidgets.QGridLayout()
        curve_script_layout.addLayout(curve_script_grid_layout)

        # ----------------------------------------------------------------------
        self.store_curve_script_button = SmartButton()
        curve_script_grid_layout.addWidget(self.store_curve_script_button, 0, 0)
        # ----------------------------------------------------------------------

        # ---------------------------------------------------------------------
        self.create_curve_from_script_button = SmartButton()
        curve_script_grid_layout.addWidget(self.create_curve_from_script_button,
                                           0, 1)
        # ----------------------------------------------------------------------

    @property
    def controller(self):
        if self._controller is None:
            raise NoControllerError('Please set a controller first.')
        return self._controller

    @property
    def model(self):
        return self.controller.model

    @property
    def curve_scripts(self):
        return self.controller.curve_scripts

    @property
    def selected_items(self):
        return self.controller.selected_items

    def _script_selected_curve(self):
        self.controller.script_selected_curve()
        self._update_curve_scripts_line()

    def set_controller(self, controller):
        self._controller = controller
        self.script_selected_curve_btn.subscribe(self._script_selected_curve)
        self.store_curve_script_button.subscribe(
            self.controller.store_curve_script)
        self.create_curve_from_script_button.subscribe(
            self.controller.create_curve_from_script)
        self._initialize()

    # Private callbacks
    def _update_curve_scripts_line(self):
        self.curve_scripts_line.setText(str(self.curve_scripts))

    def _group_box_clicked(self):
        self.visibility_widget.setVisible(self.isChecked())

    def _initialize(self):
        self._update_curve_scripts_line()
        # self.setChecked(False)
        # self._group_box_clicked()

    def _curve_script_line_text_changed(self, text):
        LOGGER.debug(f'text: {text}')
        return

    def get_subscribers(self, event):
        return self.events[event]

    def register(self, event, who, callback=None):
        LOGGER.debug(f'registering object {who} as a subscriber for event '
                     f'{event} with callback {callback}')
        if callback is None:
            callback = getattr(who, 'update')
        self.get_subscribers(event)[who] = callback

    def unregister(self, event, who):
        del self.get_subscribers(event)[who]

    def dispatch(self, event, message):
        for subscriber, callback in list(self.get_subscribers(event).items()):
            LOGGER.debug('event: {}'.format(event))
            LOGGER.debug('subscriber: {}'.format(subscriber))
            LOGGER.debug('callback: {}'.format(callback))
            callback()
