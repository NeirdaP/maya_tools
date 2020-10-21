__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_gui, ReM_lib
import maya.cmds as mc
from PySide2.QtWidgets import QMainWindow, QWidget, QGridLayout, QPushButton
from functools import partial


class ColorTool(QMainWindow):

    def __init__(self, parent=ReM_gui.getMayaWindow()):
        
        # run ui
        super(ColorTool, self).__init__(parent)
        self.setObjectName('ReM_colorTool')
        self.setWindowTitle('ReM_colorTool')

        # central widget
        self.mainWidget = QWidget()
        self.setCentralWidget(self.mainWidget)

        # grid layout
        self.gridLayout = QGridLayout()
        self.mainWidget.setLayout(self.gridLayout)
        self.gridLayout.setHorizontalSpacing(1)
        self.gridLayout.setVerticalSpacing(1)

        # button colors
        index = range(32)
        names = [''] * len(index)
        colors = [mc.colorIndex(i+1, q=True, hsv=False) for i in range(len(names)-1)]
        positions = [(i, j) for i in range(4) for j in range(8)]
        for position, name, color, i in zip(positions, names, colors, index):
            button = QPushButton(name)
            button.setStyleSheet('background-color: rgb({0},{1},{2});'.format(color[0]*255, color[1]*255, color[2]*255))
            self.gridLayout.addWidget(button, *position)
            # button.clicked.connect(partial(ReM_lib.setNodeColor, mc.ls(sl=True), colorIndex=i+ 1))
            button.clicked.connect(lambda col=i+1: ReM_lib.setNodeColor(mc.ls(sl=True), colorIndex=col))

        # button default
        self.btn_default = QPushButton('D')
        self.gridLayout.addWidget(self.btn_default, 3, 7)
        self.btn_default.clicked.connect(partial(ReM_lib.setNodeColor, mc.ls(sl=True), default=0))