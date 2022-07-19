from qtpy import QtWidgets


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, parent=None):
        QtWidgets.QMainWindow.__init__(self, parent)
        self.setWindowTitle("Blender Kabaret Context")
        self.resize(800, 700)
        self.setDockNestingEnabled(True)

        central = QtWidgets.QLabel()
        self.setCentralWidget(central)

        self.closed = False

        self.settings = QtCore.QSettings('Supamonks', 'Blender')
        geometry = self.settings.value('geometry', '')
        if geometry:
            self.restoreGeometry(geometry)

    def save_geometry(self):
        geometry = self.saveGeometry()
        self.settings.setValue('geometry', geometry)

    def closeEvent(self, event):
        for dock in self.findChildren(QtWidgets.QDockWidget):
            dock.close()

        self.closed = True

        self.save_geometry()

        return QtWidgets.QMainWindow.closeEvent(self, event)

    def event(self, event):
        if event.type() == QtCore.QEvent.WindowActivate:
            for dock in self.findChildren(QtWidgets.QDockWidget):
                # dock.activate()
                pass

        return QtWidgets.QMainWindow.event(self, event)