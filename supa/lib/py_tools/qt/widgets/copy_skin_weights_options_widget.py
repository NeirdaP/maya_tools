from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QGridLayout, QVBoxLayout, QRadioButton,
                               QComboBox, QLabel, )

from smks_core.logging import LOGGER
from smks_core.rigging.skinning import (SurfaceAssociationsEnum,
                                        INFLUENCE_ASSOCIATIONS, )


class CopySkinWeightsOptionsWidget(QWidget):
    surface_association_text_signal = Signal(str)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        # Surface association -------------------------------------------------
        surface_association_layout = QVBoxLayout()
        self.closest_point_rb = QRadioButton(
            SurfaceAssociationsEnum.CLOSEST_POINT)
        self.ray_cast_rb = QRadioButton(SurfaceAssociationsEnum.RAY_CAST)
        self.closest_component_rb = QRadioButton(
            SurfaceAssociationsEnum.CLOSEST_COMPONENT)

        surface_association_layout.addWidget(self.closest_point_rb)
        surface_association_layout.addWidget(self.ray_cast_rb)
        surface_association_layout.addWidget(self.closest_component_rb)

        # Influence association -----------------------------------------------
        influence_association_layout = QGridLayout()
        self.inf_ass1_cb_box = QComboBox()
        self.inf_ass2_cb_box = QComboBox()
        self.inf_ass3_cb_box = QComboBox()

        label = 'Influence Association '
        for i, widget in enumerate((self.inf_ass1_cb_box,
                                    self.inf_ass2_cb_box,
                                    self.inf_ass3_cb_box)):
            q_label = QLabel(f'{label}{i + 1}:')
            influence_association_layout.addWidget(q_label, i, 0)
            influence_association_layout.addWidget(widget, i, 1)
        # ---------------------------------------------------------------------

        self.layout().addLayout(surface_association_layout, 0, 0)
        self.layout().addLayout(influence_association_layout, 0, 1)
        LOGGER.info(f'self.closest_point_rb: {self.closest_point_rb}')

    @property
    def controller(self):
        return self._controller

    def _set_surface_association(self):
        # Get the selected radio button's text
        selected_option = self.sender().text()

        # Emit the custom textSignal with the selected option's text
        self.surface_association_text_signal.emit(selected_option)

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller MayaRiggingController: controller instance
        """
        self._controller = controller

        LOGGER.info(f'self.closest_point_rb: {self.closest_point_rb}')
        self.closest_point_rb.clicked.connect(self._set_surface_association)
        self.ray_cast_rb.clicked.connect(self._set_surface_association)
        self.closest_component_rb.clicked.connect(self._set_surface_association)

        for cb in (self.inf_ass1_cb_box, self.inf_ass2_cb_box,
                   self.inf_ass3_cb_box):
            cb.addItems(INFLUENCE_ASSOCIATIONS)
        self.inf_ass1_cb_box.currentIndexChanged.connect(
            controller.set_influence_association1)
        self.inf_ass2_cb_box.currentIndexChanged.connect(
            controller.set_influence_association2)
        self.inf_ass3_cb_box.currentIndexChanged.connect(
            controller.set_influence_association3)
        self.surface_association_text_signal.connect(
            controller.set_surface_association)

        self.closest_component_rb.setChecked(True)

        LOGGER.info(f'Setting currentText on {self.inf_ass1_cb_box}: '
                    f'{self.controller.influence_association1}')
        self.inf_ass1_cb_box.setCurrentText(controller.influence_association1)
        LOGGER.info(f'Setting currentText on {self.inf_ass2_cb_box}: '
                    f'{controller.influence_association2}')
        self.inf_ass2_cb_box.setCurrentText(controller.influence_association2)
        LOGGER.info(f'Setting currentText on {self.inf_ass3_cb_box}: '
                    f'{controller.influence_association3}')
        self.inf_ass3_cb_box.setCurrentText(controller.influence_association3)
