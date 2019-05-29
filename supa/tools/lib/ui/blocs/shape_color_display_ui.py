import logging
from qtpy import QtWidgets
from supa.tools.lib.ui.bank import color_picker
from supa.tools.lib.py_tools.maya import display, shapes, selection

reload(display)
reload(shapes)
reload(selection)


class ShapeColorDisplayUi(QtWidgets.QGroupBox):
    def __init__(
            self, title='Shapes Color Display', model=None,
            parent=None):

        super(ShapeColorDisplayUi, self).__init__(title, parent=parent)

        self.model = model

        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        # Qt -----------------------------------------------------------------
        intermediate_layout = QtWidgets.QVBoxLayout()
        self.setLayout(intermediate_layout)

        self.visibility_widget = QtWidgets.QWidget()
        intermediate_layout.addWidget(self.visibility_widget)

        set_members_display_layout = QtWidgets.QVBoxLayout()
        self.visibility_widget.setLayout(set_members_display_layout)

        # QTableWidget --------------------------------------------------------
        table = color_picker.ColorPicker()
        # ----------------------------------------------------------------------

        set_members_display_layout.addWidget(table)
        set_members_display_layout.addStretch()
