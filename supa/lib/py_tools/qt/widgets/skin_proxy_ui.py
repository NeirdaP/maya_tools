from smks_core.logging import LOGGER
from qtpy import QtCore, QtGui, QtWidgets

from smks_core.utils.python.properties import model_property
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import combo_boxes
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders import \
    skin_proxy_builder
from smks_core.utils.maya import selection
from smks_core.utils.maya import naming as maya_name


class SkinProxyNameInputDialog(QtWidgets.QInputDialog):
    """Skin Proxy Name Input Dialog."""

    def __init__(self, pre_filled_text=''):
        """Constructor."""
        super(SkinProxyNameInputDialog, self).__init__()

        self.setLabelText('Please enter rivet name')
        if pre_filled_text:
            self.setTextValue(pre_filled_text)


class SkinProxyUi(QtWidgets.QWidget):
    """Skin Proxy Ui."""

    def __init__(self, parent=None):
        """Constructor."""
        super(SkinProxyUi, self).__init__(parent=parent)

        self._controller = None

        # Skin Proxy ----------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        options_layout = QtWidgets.QGridLayout()
        validator = QtGui.QDoubleValidator()

        self.pre_inter_label = QtWidgets.QLabel()
        self.post_inter_label = QtWidgets.QLabel()
        self.pre_inter_line_edit = QtWidgets.QLineEdit()
        self.post_inter_line_edit = QtWidgets.QLineEdit()

        settings = (
            (self.pre_inter_label, self.pre_inter_line_edit),
            (self.post_inter_label, self.post_inter_line_edit))
        for column, widgets in enumerate(settings):
            label, line_edit = widgets
            label.setAlignment(QtCore.Qt.AlignCenter)
            line_edit.setValidator(validator)
            for row, widget in enumerate(widgets):
                options_layout.addWidget(widget, row, column)

        # Axis Combo Box ------------------------------------------------------
        # ----------------------------------------------------------------------
        chain_axis_label = QtWidgets.QLabel('Chain Axis')
        chain_axis_label.setAlignment(QtCore.Qt.AlignCenter)
        self.axis_combo_box = combo_boxes.OptionalAxisComboBox()
        options_layout.addWidget(chain_axis_label, 0, 2)
        options_layout.addWidget(self.axis_combo_box, 1, 2)

        # Create Skin Proxy Button --------------------------------------------
        #
        create_skin_proxy_button = sw.ExpandingButton(
            self._create_skin_proxy, sw.SmartIcon('skin_proxy'))
        # ----------------------------------------------------------------------

        layout.addLayout(options_layout)
        layout.addWidget(create_skin_proxy_button)

        self.setLayout(layout)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    pre_inter = model_property('pre_inter', None)
    post_inter = model_property('post_inter', None)

    def _create_skin_proxy(self):
        """Create a skin proxy from the selected joints."""
        selected_items = selection.get_selected_items()
        plural = 's' * (len(selected_items) > 1)
        LOGGER.debug(f'{len(selected_items)} item{plural} selected: '
                     f'{selected_items}')
        LOGGER.debug(f'self.pre_inter: {self.pre_inter}')
        LOGGER.debug(f'self.post_inter: {self.post_inter}')

        name = maya_name.get_base_name(selected_items[0])
        my_instance = SkinProxyNameInputDialog(name)
        if my_instance.exec_():
            name = my_instance.textValue()

            skin_proxy_builder.create_skin_proxy(
                selected_items,
                pre_inter=self.pre_inter,
                post_inter=self.post_inter,
                name=name,
                main_axis=self.axis_combo_box.get_axis_vec())

    def _set_pre_inter(self, text):
        """
        Set model attr to text value
        :param text: new pre_inter text
        :type text: str
        """
        self.model.pre_inter = text

    def _set_post_inter(self, text):
        """
        Set model attr to text value
        :param text: new pre_inter text
        :type text: str
        """
        self.model.post_inter = text

    def set_controller(self, controller):
        self._controller = controller
        settings = (
            (self.pre_inter_label, self.pre_inter_line_edit, self.pre_inter,
             self._set_pre_inter),
            (self.post_inter_label, self.post_inter_line_edit, self.post_inter,
             self._set_post_inter))
        for label, line_edit, model_var, callback in settings:
            line_edit.setText(str(model_var))
            label.setText(utils.get_nice_name(callback))
            line_edit.textChanged.connect(callback)
