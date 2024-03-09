"""Skin Tools Module."""
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QGroupBox,
                            QTabWidget)

from .copy_skin_weights_buttons_widget import CopySkinWeightsButtonsWidget
from .copy_skin_weights_options_widget import CopySkinWeightsOptionsWidget
from .skin_proxy_copy_widget import SkinProxyCopyWidget
from ..smart_widgets import SmartIcon
from ..utils import get_tool_tip


class CopySkinWeightsWidget(QWidget):
    """Copy Skin Weights"""

    ui_name = 'CopySkinWeightsWidget'
    icon_name = 'copy'


    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QVBoxLayout())

        # Options #############################################################
        self.options_widget = CopySkinWeightsOptionsWidget()

        options_group_box = QGroupBox('Copy Skin Weights Options')
        options_layout = QVBoxLayout()
        options_group_box.setLayout(options_layout)
        options_layout.addWidget(self.options_widget)

        # Tools ###############################################################
        tab_widget = QTabWidget()
        self.buttons_widget = CopySkinWeightsButtonsWidget()
        self.skin_proxy_widget = SkinProxyCopyWidget()

        for i, widget in enumerate((self.buttons_widget,
                                    self.skin_proxy_widget)):
            tab_widget.addTab(widget, SmartIcon(widget.icon_name), '')
            tab_widget.setTabToolTip(i, get_tool_tip(widget))

        self.layout().addWidget(options_group_box)
        self.layout().addWidget(tab_widget)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller MayaRiggingController: controller instance
        """
        self._controller = controller

        # sub widgets
        self.options_widget.set_controller(controller)
        self.buttons_widget.set_controller(controller)
        self.skin_proxy_widget.set_controller(controller)
