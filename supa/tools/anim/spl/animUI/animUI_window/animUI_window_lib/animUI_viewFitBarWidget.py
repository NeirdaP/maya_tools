from PySide import QtGui, QtCore

from animUI_window.animUI_utilities_lib.animUI_variables       import animUI_variables       as var
from animUI_window.animUI_utilities_lib.animUI_windowUtilities import animUI_windowUtilities as wut


class animUI_viewFitBarWidget(QtGui.QWidget):
    def __init__(self, parent):
        self.wid_main = parent
        super(animUI_viewFitBarWidget, self).__init__()
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.layout_main = wut().create_qvbLayout(0,[0,0,0,0])
        self.setLayout(self.layout_main)
        self.path_icon = var().path_iconDefault() + '/viewFit_icons'

    def define_mainLayout(self):
        list_btn = ['all', 'facial', 'head', 'spine', 'l_arm', 'l_hand', 'l_leg', 'r_arm', 'r_hand', 'r_leg', 'custom']

        lyt_cbox = QtGui.QHBoxLayout()
        lyt_cbox.setAlignment(QtCore.Qt.AlignCenter)
        self.box_select = QtGui.QRadioButton()
        self.box_select.setStyleSheet("QRadioButton::indicator { width: 20px; height: 20px;}")
        self.box_select.setFixedSize(23,23)
        lyt_cbox.addWidget(self.box_select)
        self.layout_main.addLayout(lyt_cbox)
        self.layout_main.addStretch(0)

        for i in range(len(list_btn)):
            path_icon = self.path_icon + '/animUI_vf_' + list_btn[i] + '_pic'
            btn = wut().create_iconButtonSized('', 40, 40, path_icon)
            self.layout_main.addWidget(btn)
            self.layout_main.addStretch(0)

            btn.clicked.connect(lambda it=i, name=list_btn[i]: self.viewFit_on(name))

    def viewFit_on(self, name):
        '''
        Zoom sur les shapes du group concerne
        Si self.box_select est coche, cela selectionnera en plus les shapes
        :param name:
        :return:
        '''
        wid_view = self.wid_main.wid_view
        state    = self.box_select.isChecked()

        all_grp  = wid_view.myModel.get_all_grpsShapes(wid_view.canvas0.canvas.scene())
        source   = QtCore.QRectF()
        for grp in all_grp:
            if name in grp._control_id:
                if state:
                    grp.trigger_all()
                items  = wid_view.myModel.get_itemFromGrp(grp)

                for each in items:
                    source = source.united(each.sceneBoundingRect())
                source = source.united(grp.sceneBoundingRect())

        wid_view.canvas0.canvas.fitInView(source, QtCore.Qt.KeepAspectRatio)
