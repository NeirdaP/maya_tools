from PySide import QtGui, QtCore

from animUI_window.animUI_command_lib.animUI_btnCmds           import animUI_btnCmds         as bCmds
from animUI_window.animUI_utilities_lib.animUI_variables       import animUI_variables       as var
from animUI_window.animUI_utilities_lib.animUI_windowUtilities import animUI_windowUtilities as wut



class animUI_animBarWidget(QtGui.QWidget):
    def __init__(self):
        '''
        Widget du menu animation
        -> Tools allant du switch camera, menu graph editor, spl, mia, ...
        '''
        super(animUI_animBarWidget, self).__init__()
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.layout_main = wut().create_qvbLayout(0,[5,10,5,0])
        self.setLayout(self.layout_main)
        self.path_icon = var().path_iconDefault() + '/animBar_icons'

    def define_mainLayout(self):
        list_btn = ['graphEdMenu',
                    'motionTrail',
                    'spl',
                    'autoTangeant', 'splineTangeant', 'clampedTangeant', 'linearTangeant', 'flatTangeant', 'stepTangeant', 'plateauTangeant']

        for i in range(len(list_btn)):
            path_new = self.path_icon + '/animUI_ab_' + list_btn[i] + '_pic'
            if i == 0:
                path_new = 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/_shared/_icons/automonk_icons/icons/amGraphButton.png'
            btn = wut().create_iconButtonSized('', 25, 25, path_new)
            btn.setFlat(True)
            self.layout_main.addWidget(btn)
            self.layout_main.addStretch(0)

            if i < 3:
                btn.clicked.connect(lambda valI=i, val = i: bCmds().animBar_cmds(val))
            elif i >= 3:
                btn.clicked.connect(lambda valI=i, val=i, tanjVal = i-4: bCmds().animBar_cmds(val, tanjVal))

