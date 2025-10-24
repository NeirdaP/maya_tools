from qtpy import QtWidgets

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.third_parties.dpk_bcs import bcs_tools
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.qt.dialogs.info_dialog import InfoDialog
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class CleanTab(QtWidgets.QWidget):
    """Check Tab Widget"""

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().addWidget(SmartButton(callback=self._clean_bcs_nodes))
        self.layout().addStretch()

    @staticmethod
    def _get_bcs_nodes():
        """
        Return all bcs nodes in the scene
        """
        bcs_nodes = bcs_tools.get_bcs_nodes()
        LOGGER.info(f'Found {bcs_nodes} bcs_nodes in the scene')
        for bcs_node in bcs_nodes:
            LOGGER.info(f'{SPACE}- {bcs_node}')
        return bcs_nodes

    def _clean_bcs_nodes(self):
        """
        Remove every bcs node from the scene
        """
        bcs_nodes = self._get_bcs_nodes()
        if bcs_nodes:
            confirm_dialog = RoundedConfirmDialog(f'You are about to delete '
                                           f'{len(bcs_nodes)} DPK_bcs nodes '
                                           f'from the scene. '
                                           f'Do you wish to continue?')
            if confirm_dialog.exec_():
                bcs_tools.clean_bcs_nodes(bcs_nodes)
            else:
                raise RuntimeError('Aborted by User.')
        else:
            InfoDialog('No DPK_bcs node in the scene :)')
