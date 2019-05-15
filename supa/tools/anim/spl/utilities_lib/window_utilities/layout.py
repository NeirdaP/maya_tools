from PySide import QtGui, QtCore

class layout:
    def create_qvboxlayout(self, spacing=0, marges=(0,0,0,0), parent=None):
        layout = QtGui.QVBoxLayout()
        layout.setSpacing(spacing)
        layout.setAlignment(QtCore.Qt.AlignTop)
        self.set_contentsMargins(layout, marges)
        if parent:
            parent.setLayout(layout)
        return layout

    def create_qhboxlayout(self, width=0, spacing=0, marges=(0,0,0,0), parent=None):
        layout = QtGui.QHBoxLayout()
        if width:
            layout.setFixedWidth(100)
        layout.setSpacing(spacing)
        self.set_contentsMargins(layout, marges)
        if parent:
            parent.setLayout(layout)
        return layout

    def set_contentsMargins(self, layout, marges):
        layout.setContentsMargins(marges[0], marges[1], marges[2], marges[3])