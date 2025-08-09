from qtpy import QtCore, QtGui


# SNAPSHOT DIALOG
class SnapshotDialog(QtWidgets.QDialog):
    def __init__(self, *args):
        self.args = args
        self.parent = self.args[0]

        super(SnapshotDialog, self).__init__(self.parent)
        self._decoration_height = None
        self.winframe_w = 4
        self.winframe_h = 8
        offsetSize = self.parent.size()

        self.pixi = self.shootScreen()

        self.view = QtWidgets.QGraphicsView(self)
        self.view.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.view.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.view.setResizeAnchor(self.view.NoAnchor)
        self.view.setTransformationAnchor(self.view.NoAnchor)
        self.view.setAlignment(QtCore.Qt.AlignTop | QtCore.Qt.AlignLeft)
        self.view.setCursor(QtCore.Qt.SizeAllCursor)

        self.snapBtn = QtWidgets.QPushButton('SnapShot')
        color = QtGui.QColor(120, 75, 75)
        self.snapBtn.setStyleSheet(
            "QWidget { background-color: %s ; color: %s}"
            % (color.name(), 'white'))

        self.mainLayout = QtWidgets.QVBoxLayout()
        self.mainLayout.addWidget(self.view)
        self.mainLayout.addWidget(self.snapBtn)

        self.setWindowTitle('SPL - Snapshot')
        self.setModal(True)
        self.resize(400, 400)
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setLayout(self.mainLayout)
        color = QtGui.QColor(89, 57, 57)
        self.setStyleSheet("QWidget { background-color: %s }" % color.name())
        self.move(
            self.parent.pos().x() +
            offsetSize.width() +
            20, self.parent.pos().y() / 1.5)

        self.scene = QtWidgets.QGraphicsScene()
        self.pixItem = self.scene.addPixmap(self.pixi)
        self.view.setScene(self.scene)

        # self.snapBtn.connect(
        #     self.snapBtn, QtCore.SIGNAL("clicked()"), self.accept)

        self.snapBtn.clicked.connect(self.accept)

    def shootScreen(self):
        desktop = QtWidgets.QApplication.desktop()
        self.originalPixmap = None
        self.originalPixmap = QtGui.QPixmap.grabWindow(
            desktop.winId(), 0, 0, desktop.width(), desktop.height())
        return self.originalPixmap

    def getCropPic(self):
        newPic = QtGui.QPixmap.grabWidget(self.view)
        return newPic

    def moveEvent(self, event):
        pos = event.pos()
        x = pos.x()
        y = pos.y()
        if self._decoration_height is None:
            style = self.style()
            self._decoration_height = style.pixelMetric(
                style.PM_TitleBarHeight)
            self.winframe_w = 3
        self.pixItem.setPos(-x - self.winframe_w, -y - self._decoration_height - self.winframe_h)