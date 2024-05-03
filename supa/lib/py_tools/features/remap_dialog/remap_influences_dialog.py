from qtpy import QtCore
from qtpy.QtWidgets import (QGridLayout, QVBoxLayout, QTableWidget,
                            QTableWidgetItem, QAbstractScrollArea, QCompleter)

from smks_core.logging import LOGGER

from supa.lib.py_tools.qt.buttons.default_buttons import OkButton, CancelButton
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog


class RemapInfluencesDialog(MayaDialog):
    """
    Dialog that lists every given missing influence, and allows user to define
    a remapped influence for it. This can be used to facilitate creation of
    skin cluster with old missing influences.
    """
    ui_name = 'Remap Influences Dialog'

    def __init__(self):
        super().__init__()

        self._controller = None

        self.completer = None

        self.remap_table = dict()

        # self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        self.setModal(False)

        self.setWindowFlags(self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)

        name = 'RemapInfluencesDialog'
        self.setObjectName(name)

        self.setLayout(QVBoxLayout())

        # Table ---------------------------------------------------------------
        buttons_layout = QGridLayout()
        self.table = QTableWidget()
        self.table.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
        self.table.setColumnCount(2)
        # Set the table headers
        self.table.setHorizontalHeaderLabels(["Missing influences",
                                              "Remapped influences"])


        # Buttons ------------------------------------------------------------
        self.accept_button = OkButton(self.accept)
        self.reject_button = CancelButton(self.reject)

        settings = ((self.accept_button, self.reject_button),)
        for row, widgets in enumerate(settings):
            for column, widget in enumerate(widgets):
                buttons_layout.addWidget(widget, row, column)

        self.layout().addWidget(self.table)
        self.layout().addLayout(buttons_layout)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    def update_missing_influences(self, missing_influences, scene_joints):
        """
        Update the missing influences list widget from the
        model.missing_influences attribute
        """
        self.table.setRowCount(len(missing_influences))

        self.completer = QCompleter(scene_joints)
        LOGGER.info(f'self.completer: {self.completer}')
        self.completer.setCompletionMode(QCompleter.PopupCompletion)
        self.completer.setCaseSensitivity(
            QtCore.Qt.CaseInsensitive)  # Case-insensitive completion
        for item in self.model.remapped_influence_items:
            LOGGER.info(f'Setting self.completer {self.completer} on item: '
                        f'{item}')
            self.completer.setWidget(item)

        for row, influence in enumerate(missing_influences):
            LOGGER.info(f'Adding influence: {influence}...')
            missing_influence_item = QTableWidgetItem(influence)
            remapped_influence_item = QTableWidgetItem('')
            self.table.setItem(row, 0, missing_influence_item)
            self.table.setItem(row, 1, remapped_influence_item)
            self.model.missing_influence_items.append(missing_influence_item)
            self.model.remapped_influence_items.append(remapped_influence_item)
        self.table.resizeColumnToContents(0)
        self.table.resizeColumnToContents(1)

    def get_remap_table(self):
        """
        :return: remapped influences dict.
        :rtype: dict
        """
        remap_table = {}
        LOGGER.info('Building remap_table...')
        for row in self.table.rowCount():
            missing_influence_item = self.table.item(row, 0)
            remapped_influence_item = self.table.item(row, 1)
            missing_influence = missing_influence_item.text()
            remapped_influence = remapped_influence_item.text()
            remap_table[missing_influence] = remapped_influence
        return remap_table

    def set_controller(self, controller):
        self._controller = controller

        self.table.itemPressed.connect(controller.change_remapped_influence)
        self.table.itemChanged.connect(controller.check_remapped_influence)
