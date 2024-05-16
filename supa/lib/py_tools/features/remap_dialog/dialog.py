from qtpy.QtWidgets import (QDialog, QLabel, QGridLayout, QVBoxLayout, QWidget,
                            QScrollArea, QPushButton)

from smks_core.logging import LOGGER, SPACE
from supa.lib.py_tools.features.remap_dialog.widgets import (MissingLineEdit,
                                                             RemapLineEdit)

class RemapInfluencesDialog(QDialog):
    """
    Dialog that lists every given missing influence, and allows user to define
    a remapped influence for it. This can be used to facilitate creation of
    skin cluster with old missing influences.
    """
    ui_name = 'Remap Influences Dialog'

    def __init__(self):
        super().__init__()

        self._controller = None
        self.remap_dict = {}

        self.completer = None

        self._line_edits = []

        self.remap_table = dict()

        # self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        # self.setModal(True)

        # self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        self.message_label = QLabel()

        name = 'RemapInfluencesDialog'
        self.setObjectName(name)

        self.setLayout(QVBoxLayout())

        # Scroll Area ---------------------------------------------------------
        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)

        influences_widget = QWidget()
        self.influences_layout = QGridLayout()
        self.influences_layout.setColumnStretch(0, 0)
        self.influences_layout.setColumnStretch(1, 1)
        influences_widget.setLayout(QVBoxLayout())
        influences_widget.layout().addLayout(self.influences_layout)
        influences_widget.layout().addStretch(1)

        scroll_area.setWidget(influences_widget)

        # Allow the scroll area to resize its content
        scroll_area.setWidgetResizable(True)

        scroll_area.setSizeAdjustPolicy(QScrollArea.AdjustToContents)

        # Buttons ------------------------------------------------------------
        buttons_layout = QGridLayout()
        self.accept_button = QPushButton('Ok')
        self.reject_button = QPushButton('Cancel')

        self.accept_button.clicked.connect(self.accept)
        self.reject_button.clicked.connect(self.reject)

        buttons_layout.addWidget(self.accept_button, 0, 0)
        buttons_layout.addWidget(self.reject_button, 0, 1)

        self.layout().addWidget(self.message_label)
        self.layout().addWidget(scroll_area)
        self.layout().addLayout(buttons_layout)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    @property
    def line_edits(self):
        return self._line_edits

    def clear_influences_layout(self):
        for widget in self.influences_layout.children():
            widget.deleteLater()

    def update_missing_influences_widget(self, missing_influences,
                                         scene_joints):
        # LOGGER.info('Updating missing_influences_widget...')
        self.message_label.setText(f'{len(missing_influences)} missing '
                                   f'influences need remapping.')
        self.clear_influences_layout()

        # Create a custom validator and set it on the QLineEdit
        # validator = CompleterValidator(completer)

        layout = self.influences_layout
        self._line_edits = []
        for i, influence in enumerate(missing_influences):

            missing_influence_line_edit = MissingLineEdit(influence)
            missing_influence_line_edit.setReadOnly(True)
            line_edit = RemapLineEdit(influence, scene_joints)
            self._line_edits.append(line_edit)
            layout.addWidget(missing_influence_line_edit, i, 0)
            layout.addWidget(line_edit, i, 1)

    def get_remap_dict(self) -> dict:
        """
        :return: remapped influences dict.
        :rtype: dict
        """
        _ = SPACE
        # LOGGER.info('Building remap_dict...')
        remap_dict = {}
        # LOGGER.info(f'self.influences_layout: {self.influences_layout}')
        # LOGGER.info(f'self.influences_layout.children(): '
        #             f'{self.influences_layout.children()}')
        for line_edit in self.line_edits:
            # LOGGER.info(f'{_}- line_edit: {line_edit}')
            item_dict = line_edit.get_mapping_dict()
            # LOGGER.info(f'{_ * 2}- item is of type RemapLineEdit! '
            #             f'Updating remap_dict with item_dict: {item_dict}')
            remap_dict.update(item_dict)
        LOGGER.info('remap_dict:')
        for key, value in remap_dict.items():
            LOGGER.info(f'{_}- {key}: {value}')
        return remap_dict

    def set_controller(self, controller):
        self._controller = controller
