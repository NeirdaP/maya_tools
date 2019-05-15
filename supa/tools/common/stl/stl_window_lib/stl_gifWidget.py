from qtpy import QtCore, QtGui, QtWidgets

class label_movie(QtGui.QMovie):
    def __init__(self, parent, fileName):
        self.parent = parent
        self.fileName = fileName

        QtGui.QMovie.__init__(self)
        self.setFileName(self.fileName)
        self.start()
        self.parent.setMovie(self)

        self.setMovie()

    def setMovie(self):
        self.parent.setMovie(self)

        s = self.currentImage().size()
        self._movieWidth = s.width()
        self._movieHeight = s.height()