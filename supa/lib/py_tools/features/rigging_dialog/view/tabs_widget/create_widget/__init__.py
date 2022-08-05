from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .display_widget import DisplayWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .rivets_widget import RivetsWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .snap_items_widget import SnapItemsWidget


class ButtonsLayout(QtWidgets.QGridLayout):
    def __init__(self, *args, **kwargs):
        super(ButtonsLayout, self).__init__(*args, **kwargs)
        self._controller = None

        settings = (
            (self._create, 5, -1),
            (self._create_multiple, 5, -1),
            # (self._set_color, 0, False),
            # (self.controller.resize, 0, False),
        )
        for column, (callback, stretch_value, label) in enumerate(settings):
            LOGGER.debug('callback: {}'.format(callback))
            LOGGER.debug('label: {}'.format(label))
            button = sw.SmartButton(callback, label=label)
            self.addWidget(button, 0, column)
            self.setColumnStretch(column, stretch_value)

    @property
    def controller(self):
        return self._controller

    # @decorators.notify_user
    # def _set_color(self):
    #     self.controller.set_color()

    @decorators.notify_user
    def _create(self):
        """Create items."""
        self.controller.create_items()

    @decorators.notify_user
    def _create_multiple(self):
        """Create items."""
        self.controller.create_multiple_items()

    def set_controller(self, controller):
        self._controller = controller


class CreateWidget(QtWidgets.QWidget):
    """Create Items."""
    def __init__(self, *args, **kwargs):
        """Initialize Constructor."""
        super(CreateWidget, self).__init__(*args, **kwargs)
        self._controller = None

        # self.controller.extend_model(SnapItemsUiModel())
        # self.controller.extend_model(RivetsUiModel())

        self.setLayout(QtWidgets.QVBoxLayout())
        # self.layout().setContentsMargins(0, 0, 0, 0)

        # grid_layout = QtWidgets.QGridLayout()
        # group_names = ('Create', 'Snap', 'Display', 'Rivet')
        # for row, group_name in enumerate(group_names):
        #     grid_layout.addWidget(QtWidgets.QGroupBox(group_name), row, 0)
        # self.layout().addLayout(grid_layout)

        self.buttons_layout = ButtonsLayout()
        self.snap_items_widget = SnapItemsWidget()
        self.display_widget = DisplayWidget()
        self.rivets_widget = RivetsWidget()

        self.layout().addLayout(self.buttons_layout)
        self.layout().addWidget(self.snap_items_widget)
        self.layout().addWidget(self.display_widget)
        self.layout().addWidget(self.rivets_widget)
        self.layout().addStretch()

    def set_controller(self, controller):
        self._controller = controller

        self.buttons_layout.set_controller(controller)
        self.snap_items_widget.set_controller(controller)
        self.display_widget.set_controller(controller)
        self.rivets_widget.set_controller(controller)
