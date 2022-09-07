import os, sys
from . import minus_animForLocators
setup = minus_animForLocators.AnimForLoc()

def import_commands():
    this_path = os.path.dirname(__file__)
    path_UI   = this_path.replace('commands_utilities\\minus_commands', 'window_utilities\\UI_premade')
    if not path_UI in sys.path:
        sys.path.append(path_UI)
import_commands()
import basic_forMayaDialog
from . import minus_setup_grappeDeBallons

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy import QtGui, QtWidgets


class setup_grappeDeBallons_dialog(basic_forMayaDialog.basic_forMayaDialog):
    def declare_commands(self):
        self.setup = minus_setup_grappeDeBallons.setup_grappeDeBallons()
        import maya.cmds
        self.cmds = maya.cmds

    def add_sep(self, layout):
        sep = QtWidgets.QFrame()
        sep.setFrameShape(QtWidgets.QFrame.HLine)
        sep.setFrameShadow(QtWidgets.QFrame.Sunken)
        layout.addWidget(sep)

    def _build(self):
        self._clean_before_openning()
        self.declare_commands()
        self.declare_toolName('setup_grappeDeBallons_dial')
        self.setWindowTitle('Minus setup  -  GRAPPE_DE_BALLONS')
        self.resize(200, 200)
        self.layout_main.setContentsMargins(10,15,10,10)
        self.layout_main.setSpacing(15)

        #### BUILDING ...
        # Choose name
        layout_name = QtWidgets.QHBoxLayout()
        self.line_name = QtWidgets.QLineEdit()
        layout_name.addWidget(QtWidgets.QLabel('Enter name'))
        layout_name.addWidget(self.line_name)

        # Enter points
        layout_pointsBase = QtWidgets.QHBoxLayout()
        layout_pointsEnd  = QtWidgets.QHBoxLayout()
        self.lbl_pntBase = QtWidgets.QLabel('-')
        self.lbl_pntEnd  = QtWidgets.QLabel('-')
        self.lbl_pntBase.setFixedWidth(40)
        self.lbl_pntEnd.setFixedWidth(40)
        self.btn_pntBase  = QtWidgets.QPushButton('<')
        self.btn_pntEnd   = QtWidgets.QPushButton('<')
        self.btn_pntBase.setFixedSize(25, 25)
        self.btn_pntEnd.setFixedSize (25, 25)
        layout_pointsBase.addWidget(QtWidgets.QLabel('Choose base point :'))
        layout_pointsBase.addWidget(self.lbl_pntBase)
        layout_pointsBase.addWidget(self.btn_pntBase)
        layout_pointsEnd.addWidget(QtWidgets.QLabel ('Choose end point  :'))
        layout_pointsEnd.addWidget(self.lbl_pntEnd)
        layout_pointsEnd.addWidget(self.btn_pntEnd)

        # Create Setup
        self.btn_create = QtWidgets.QPushButton('CREATE SETUP')

        self.layout_main.addLayout(layout_name)
        self.add_sep(self.layout_main)
        self.layout_main.addWidget(QtWidgets.QLabel('Points at Base and End of the rope'))
        self.layout_main.addLayout(layout_pointsBase)
        self.layout_main.addLayout(layout_pointsEnd)
        self.add_sep(self.layout_main)
        self.layout_main.addWidget(self.btn_create)

        # Link to commands
        self.clear_points()
        self.btn_pntBase.clicked.connect(lambda: self.enter_points(0))
        self.btn_pntEnd.clicked.connect(lambda: self.enter_points(1))
        self.btn_create.clicked.connect(self.do_setup)

    def set_pointsBase(self, transform):
        self.pointsBase = transform
    def set_pointsEnd(self, transform):
        self.pointsEnd  = transform

    def enter_points(self, mode):
        sel = self.cmds.ls(sl=True)
        if not sel:
            self.cmds.error("You must select something : an object or vertices.... In order to get a center point.")

        transform = self.setup.get_centerFromBBox(sel)

        if mode == 0:
            self.lbl_pntBase.setText('OK')
            self.set_pointsBase(transform)
        elif mode == 1:
            self.lbl_pntEnd.setText('OK')
            self.set_pointsEnd(transform)

    def clear_points(self):
        self.lbl_pntBase.setText('-')
        self.set_pointsBase([])
        self.lbl_pntEnd.setText('-')
        self.set_pointsEnd([])
        self.line_name.setText('')

    def do_setup(self):
        name = self.line_name.text()
        if self.pointsBase and self.pointsEnd and (self.pointsBase != self.pointsEnd):
            if name :
                print('DO SETUP')
                self.setup.setup_oneBalloon(name, {'base':self.pointsBase, 'balloon':self.pointsEnd})
                self.clear_points()
            else:
                self.cmds.warning("Enter a name")
        else:
            self.cmds.warning('You must define points Base and End')