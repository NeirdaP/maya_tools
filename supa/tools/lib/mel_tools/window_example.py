from PySide import QtGui, QtCore
import shiboken
from maya import OpenMayaUI as mui

mayaMainWindowPtr = mui.MQtUtil.mainWindow()
mayaMainWindow    = shiboken.wrapInstance(long(mayaMainWindowPtr), QtGui.QMainWindow)


class myDialog(QtGui.QDialog):
    def __init__(self):
        super(myDialog, self).__init__(parent=mayaMainWindow)
        
        btn = QtGui.QPushButton('Toto')
        
        self.layoutM = QtGui.QVBoxLayout()
        self.setLayout(self.layoutM)
        
        self.layoutM.addWidget(btn)
        
        btn.clicked.connect(self.print_toto)
    
    
    def print_toto(self):
        print 'TOTO'

myDialog().show()