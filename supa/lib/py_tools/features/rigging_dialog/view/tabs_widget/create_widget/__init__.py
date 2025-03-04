from qtpy.QtCore import Signal
from qtpy.QtWidgets import QGridLayout, QWidget, QVBoxLayout

from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .display_widget import DisplayWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .rivets_widget import RivetsWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .snap_items_widget import SnapItemsWidget
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class ButtonsLayout(QGridLayout):
    create_dag_node_clicked = Signal()
    create_multiple_dag_nodes_clicked = Signal()

    def __init__(self):
        super().__init__()

        create_dag_node_button = SmartButton(icon=SmartIcon('create'))
        create_dag_node_button.clicked.connect(
                self.create_dag_node_clicked.emit)

        create_multiple_dag_nodes_button = SmartButton(icon=SmartIcon(
                'create_multiple'))
        create_multiple_dag_nodes_button.clicked.connect(
                self.create_multiple_dag_nodes_clicked.emit)

        settings = ((create_dag_node_button, 5),
                    (create_multiple_dag_nodes_button, 5))
        for column, (button, stretch_value) in enumerate(settings):
            self.addWidget(button, 0, column)
            self.setColumnStretch(column, stretch_value)


class CreateWidget(QWidget):
    """Create Items."""

    def __init__(self, parent=None):
        """Initialize Constructor."""
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())

        self.buttons_layout = ButtonsLayout()
        self.snap_items_widget = SnapItemsWidget()
        self.display_widget = DisplayWidget()
        self.rivets_widget = RivetsWidget()

        self.layout().addLayout(self.buttons_layout)
        self.layout().addWidget(self.snap_items_widget)
        self.layout().addWidget(self.display_widget)
        self.layout().addWidget(self.rivets_widget)
        self.layout().addStretch()
