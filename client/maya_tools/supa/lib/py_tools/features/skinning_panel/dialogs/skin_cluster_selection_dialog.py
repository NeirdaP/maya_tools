from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                            QComboBox,
                            QPushButton)

from smks_core.src.logging.singletons import LOGGER


class SkinClusterSelectionDialog(QDialog):

    def __init__(self, geometry, skin_clusters):
        super().__init__()

        self._controller = None

        self.setLayout(QVBoxLayout())
        self.setModal(True)

        skin_clusters_layout = QHBoxLayout()
        amount_label = QLabel(f'{len(skin_clusters)}')
        amount_label.setStyleSheet('QLabel{color: yellow; font: bold}')
        skin_clusters_label = QLabel(f'skinCluster nodes '
                                     f'are deforming:')
        skin_clusters_layout.addWidget(amount_label)
        skin_clusters_layout.addWidget(skin_clusters_label)
        skin_clusters_layout.addStretch()

        geometry_label = QLabel(f'{geometry}')
        geometry_label.setStyleSheet('QLabel{color: lime}; font: bold')
        geometry_label.setAlignment(Qt.AlignCenter)
        please_label = QLabel('Please select one:')

        self.skin_clusters = skin_clusters
        self.skin_cluster_names = [_.nodeName() for _ in skin_clusters]

        self.combo_box = QComboBox()
        self.combo_box.addItems(self.skin_cluster_names)

        self.button = QPushButton('Confirm')
        self.button.clicked.connect(self.accept)

        self.layout().addLayout(skin_clusters_layout)
        self.layout().addWidget(geometry_label)
        self.layout().addWidget(please_label)
        self.layout().addWidget(self.combo_box)
        self.layout().addWidget(self.button)

    @property
    def controller(self):
        return self._controller

    @property
    def selected_skin_cluster(self):
        selected_skin_cluster = self.skin_cluster_names[
            self.combo_box.currentIndex()]
        LOGGER.info(f'selected_skin_cluster: {selected_skin_cluster}')
        return selected_skin_cluster
