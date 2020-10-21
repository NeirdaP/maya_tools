# -*- coding: utf-8 -*-
'''
Created on 14 oct. 2015

@author: ogeorges
'''

from functools import partial
from maya.OpenMayaUI import MQtUtil
from os import path

from uas.common.ui.qt_abstraction import Qt
from uas.common.ui.qt_abstraction import QMainWindow, QWidget
import shiboken2 as shiboken

from dynamicToolBox import Ui_dynamicToolBox
from foundations.guiLib import QtUtils, Ressources


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2015 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class DynamicToolBoxUI(QWidget, Ui_dynamicToolBox, QtUtils):
    """Class to handle the Ui of the dynamic ropes
    """
    def __init__(self, parent=None):
        """
        """
        parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QWidget.__init__(self, parent)
        self.setupUi(self)
        if isinstance(parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        # Icon path
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        res = Ressources(self.iconsPath)
        self.setWindowIcon(res.icon('dynJoint'))

        # Create the frame callback
        #
        self.toolButtonDynamics.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonDynamics, self.frameDynamics))
        self.collapseState(self.toolButtonDynamics, self.frameDynamics)

        self.toolButtonRopes.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonRopes, self.frameRopes))
        self.collapseState(self.toolButtonRopes, self.frameRopes)

        self.toolButtonControls.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonControls, self.frameControls))
        self.collapseState(self.toolButtonControls, self.frameControls)

        self.toolButtonColliders.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonColliders, self.frameColliders))
        self.collapseState(self.toolButtonColliders, self.frameColliders)



