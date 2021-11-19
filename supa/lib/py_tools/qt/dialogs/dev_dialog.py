from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
import supa
import smks_core
from smks_core.utils.python import logging_tools

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


class DevDialog(MayaDockableDialog):
    """DevDialog"""
    ui_name = 'Dev_Dialog'

    def __init__(self, *args, **kwargs):
        super(DevDialog, self).__init__(*args, **kwargs)

        self.setLayout(QtWidgets.QVBoxLayout())
        self.mt_lbl = QtWidgets.QLabel(self.supa)
        self.sc_lbl = QtWidgets.QLabel(self.smks_core)
        self.layout().addWidget(self.mt_lbl)
        self.layout().addWidget(self.sc_lbl)
        self._update_labels()

    @property
    def supa(self):
        return supa.__file__

    @property
    def smks_core(self):
        return smks_core.__file__

    def _update_labels(self):
        LOGGER.info('Updating labels...')
        for lbl in (self.mt_lbl, self.sc_lbl):
            if 'E:' in lbl.text():
                LOGGER.info('E: has been found')
                lbl.setStyleSheet('QLabel {color: lime; font: bold}')
            elif 'C:' in lbl.text():
                LOGGER.info('C: has been found')
                lbl.setStyleSheet('QLabel {color: yellow; font: bold}')
            else:
                LOGGER.info('Neither E: nor C: has been found')
                lbl.setStyleSheet('QLabel {color: orange; font: bold}')
