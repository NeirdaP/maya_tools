import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import rig_tools
from supa.tools.lib.py_tools.ui.tools import ui_tools
from supa.tools.lib.py_tools.ui.blocs import create_nulls_ui

reload(selection)
reload(rig_tools)
reload(ui_tools)
reload(create_nulls_ui)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.DEBUG)


class FacialCreateUi(QtWidgets.QWidget):
    def __init__(self, model=None, parent=None):

        super(FacialCreateUi, self).__init__(parent=parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        # Create Base Joints Button -------------------------------------------
        create_base_joints_button = QtWidgets.QPushButton('Create Base Joints')
        create_base_joints_button.clicked.connect(
            self._create_base_joints_button_pushed)
        joints_pixmap = QtGui.QPixmap(ui_tools.get_maya_icon('joint'))
        joints_icon = QtGui.QIcon(joints_pixmap)
        create_base_joints_button.setIcon(joints_icon)
        layout.addWidget(create_base_joints_button)
        # ---------------------------------------------------------------------

        layout.addWidget(create_nulls_ui.CreateNullsUi())

        layout.addStretch()

        self.setLayout(layout)

    @staticmethod
    def _create_base_joints_button_pushed():
        LOGGER.error('Not implemented yet')
