from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
import maya_tools
import smks_core
import logging

SPACE = ' ' * 4


class DevDialog(MayaDockableDialog):
    """DevDialog"""
    ui_name = 'Dev_Dialog'

    def __init__(self, *args, **kwargs):
        super(DevDialog, self).__init__(*args, **kwargs)

        self.setLayout(QtWidgets.QVBoxLayout())
        self.mt_lbl = QtWidgets.QLabel(self.maya_tools)
        self.sc_lbl = QtWidgets.QLabel(self.smks_core)
        self.layout().addWidget(self.mt_lbl)
        self.layout().addWidget(self.sc_lbl)
        self._update_labels()

    @property
    def maya_tools(self):
        return maya_tools.__file__

    @property
    def smks_core(self):
        return smks_core.__file__

    def _update_labels(self):
        logging.info('Updating labels...')
        for lbl in (self.mt_lbl, self.sc_lbl):
            if 'E:' in lbl.text():
                logging.info('E: has been found')
                lbl.setStyleSheet('QLabel {color: lime; font: bold}')
            elif 'C:' in lbl.text():
                logging.info('C: has been found')
                lbl.setStyleSheet('QLabel {color: yellow; font: bold}')
            else:
                logging.info('Neither E: nor C: has been found')
                lbl.setStyleSheet('QLabel {color: orange; font: bold}')
