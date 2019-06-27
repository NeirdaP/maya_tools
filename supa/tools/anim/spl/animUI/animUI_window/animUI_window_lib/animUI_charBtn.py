from qtpy import QtGui, QtWidgets

from ..animUI_utilities_lib.animUI_windowUtilities  import animUI_windowUtilities  as wut


class animUI_charBtn(QtWidgets.QToolButton):
    def __init__(self):
        '''
        Bouton avec menu pour changer de personnage
        '''
        super(animUI_charBtn, self).__init__(parent=None)
        self.setText('Character Name')
        self.setAutoRaise(True)
        self.setFixedSize(200, 25)

        # Color
        wut().define_font(self, 12)
        wut().set_buttonBKGColor(self, [50, 50, 50], 'white')

        # Add Menu
        self.menu = QtWidgets.QMenu()
        self.setMenu(self.menu)
        self.setPopupMode(QtWidgets.QToolButton.InstantPopup)
