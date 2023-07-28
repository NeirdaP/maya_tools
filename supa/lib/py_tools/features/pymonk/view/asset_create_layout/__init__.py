from qtpy import QtWidgets, QtCore


class AssetNameLabel(QtWidgets.QLabel):
    gray = 'silver'
    green = 'lime'

    def __init__(self, *args, **kwargs):
        super(AssetNameLabel, self).__init__(*args, **kwargs)
        self.setText('')
        self.setAlignment(QtCore.Qt.AlignCenter)

    def setText(self, text):
        if not text:
            super(AssetNameLabel, self).setText(
                'No character created yet, please start by creating one.')
            self.setStyleSheet('QLabel {color: %s; font: italic 14px;}' % (
                self.gray))
        else:
            super(AssetNameLabel, self).setText(text)
            self.setStyleSheet('QLabel {color: %s; font: bold 14px;}' % (
                self.green))
