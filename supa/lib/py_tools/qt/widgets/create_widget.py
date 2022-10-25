from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.widgets.create_from_loops_widget import \
    CreateFromLoopsWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .display_widget import DisplayWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .rivets_widget import RivetsWidget
# from supa.lib.py_tools.qt.widgets.rivets_ui import RivetsUiModel
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .snap_items_ui import SnapItemsWidget
# from supa.lib.py_tools.qt.widgets.snap_items_ui import SnapItemsUiModel


# class CreateWidgetModel(extendable_model.ExtendableModel):
#     """Attributes holder model."""
#     def __init__(self):
#         """Initialize constructor."""
#         super(CreateWidgetModel, self).__init__()


class ButtonsLayout(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        super(ButtonsLayout, self).__init__(*args, **kwargs)
        self._controller = None
        self.setLayout(QtWidgets.QGridLayout())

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
            self.layout().addWidget(button, 0, column)
            self.layout().setColumnStretch(column, stretch_value)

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

        grid_layout = QtWidgets.QGridLayout()
        settings = (
            ('Create', ButtonsLayout),
            ('Snap', SnapItemsWidget),
            ('Display', DisplayWidget),
            ('Rivet', RivetsWidget),
            ('Loops', CreateFromLoopsWidget),
        )
        for i, (group_name, widget) in enumerate(settings):
            LOGGER.debug('group_name: {}'.format(group_name))
            label = QtWidgets.QGroupBox(group_name)
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(widget(), i, 1)
        self.layout().addLayout(grid_layout)

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

