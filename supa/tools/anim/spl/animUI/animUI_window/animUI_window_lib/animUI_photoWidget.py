from PySide import QtCore, QtGui

from animUI_window.animUI_utilities_lib.animUI_windowUtilities import animUI_windowUtilities as wut
from animUI_window.animUI_command_lib.animUI_btnCmds           import animUI_btnCmds         as bCmds
from animUI_window.animUI_window_lib.animUI_photoBtn           import animUI_photoBtn

class animUI_photoWidget(QtGui.QWidget):
    def __init__(self, *args):
        '''
        Widget du milieu
        -> photo ID, widget view, tools d'animation...
        :param args:
        widget parent
        '''
        self.wid_main    = args[0]
        super(animUI_photoWidget, self).__init__()
        self.layout_main = QtGui.QHBoxLayout()

        self.layout_scnd = wut().create_qvbLayout(0, [0, 0, 0, 0])
        self.layout_main.addLayout(self.layout_scnd)

        self.setLayout(self.layout_main)
        self.setMinimumHeight(500)

        self.btnI_photo = animUI_photoBtn(self.wid_main, self)
        self.lbl_photo  = QtGui.QLabel('Asset')


    def define_mainLayout(self):
        # LEFT SIDE
        layout_left   = wut().create_qvbLayout(0, [0, 0, 0, 0])
        self.wid_left = QtGui.QWidget()
        self.wid_left.setFixedWidth(120)
        self.wid_left.setLayout(layout_left)
        # UP
        self.btnI_photo.setFixedHeight(120)
        self.lbl_photo.setAlignment(QtCore.Qt.AlignCenter)
        wut().set_font(self.lbl_photo, {'size':12, 'bold':1})
        # DOWN
        layout_down   = wut().create_qvbLayout(20, [0, 30, 0, 0])
        list_label    = ['Select All', 'Reset Attributs',
                         'Mirror Sel', 'Reverse Sel',
                         'Mirror Pose', 'Reverse Pose',
                         'Switch IKFK'
                         ]
        list_btnColor = [[200, 200, 200], [200, 200, 200],
                         [250, 230, 100], [250, 230, 100],
                         [150, 150, 220], [150, 150, 220],
                         [120, 185, 125]
                         ]

        for i in range(len(list_label)):
            btn = wut().create_buttonSized(list_label[i], 120, 25)
            wut().define_font(btn, 12)
            wut().set_buttonBKGColor(btn, list_btnColor[i], 'black')
            layout_down.addWidget(btn)

            if i == 0:
                btn.clicked.connect(lambda valI=i, lbl=list_label[i], btnC=self.wid_main.wid_menuBar.btn_char: bCmds().photoBar_cmds(lbl, btnC))
            else:
                btn.clicked.connect(lambda valI=i, lbl=list_label[i]: bCmds().photoBar_cmds(lbl))

        btn_snap = wut().create_toolButton('Snap to', 120, 25)

        menu_snap = wut().add_menuToBtn(btn_snap)
        bCmds().fill_menu_snap(btn_snap, menu_snap)

        layout_down.addWidget(btn_snap)
        # Sort in layout
        layout_left.addWidget(self.btnI_photo)
        layout_left.addWidget(self.lbl_photo)
        layout_left.addLayout(layout_down)

        self.layout_scnd.addWidget(self.wid_left)
