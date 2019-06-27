from qtpy import QtCore, QtGui, QtWidgets

from ..animUI_utilities_lib.animUI_windowUtilities import animUI_windowUtilities as wut


class animUI_closeWidget(QtWidgets.QWidget):
    def __init__(self, *args):
        '''
        Widget bottom de l'UI
        -> option frame all du widget view, fermer l'UI
        :param args:
        Widget principal
        '''
        self.wid_main = args[0]
        super(animUI_closeWidget, self).__init__()
        self.layout_main = QtWidgets.QHBoxLayout()
        self.setLayout(self.layout_main)
        self.setFixedHeight(50)

        self.btn_close = wut().create_buttonSized('CLOSE', 100, 25)
        self.btn_frAll = wut().create_buttonSized('Frame ALL', 100, 25)
        self.btn_frSEL = wut().create_buttonSized('Frame Selected', 100, 25)

        self.layout_main.addWidget(self.btn_close, 1, QtCore.Qt.AlignRight)
        self.layout_main.addWidget(self.btn_frAll, 0, QtCore.Qt.AlignRight)
        self.layout_main.addWidget(self.btn_frSEL, 0, QtCore.Qt.AlignRight)


    def define_mainLayout(self):
        self.btn_close.clicked.connect(lambda : wut().close_window(self.wid_main.parent))
        self.btn_frSEL.clicked.connect(self.viewFit_on)

    def viewFit_on(self):
        wid_view   = self.wid_main.wid_view

        all_shapes = wid_view.myModel.get_all_shapes(wid_view.canvas0.canvas.scene())
        source     = QtCore.QRectF()
        for shape in all_shapes:
            if shape.is_highlighted():
                source = source.united(shape.sceneBoundingRect())

        wid_view.canvas0.canvas.fitInView(source, QtCore.Qt.KeepAspectRatio)
