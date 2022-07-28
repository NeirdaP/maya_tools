from smks_core.logging import LOGGER
from qtpy import QtCore, QtGui, QtWidgets
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import combo_boxes
from smks_core.rigging import skin_proxy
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

    def __init__(self, controller=None, parent=None):
        """Constructor."""
        super(SkinProxyUi, self).__init__(parent=parent)

        self.controller = controller

        # Skin Proxy ----------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        options_layout = QtWidgets.QGridLayout()

        validator = QtGui.QDoubleValidator()
        settings = (
            (self._pre_inter, self.pre_inter),
            (self._post_inter, self.post_inter))
        for column, (callback, model_var) in enumerate(settings):
            label_text = utils.get_nice_name(callback)
            label = QtWidgets.QLabel(label_text)
            label.setAlignment(QtCore.Qt.AlignCenter)

            line_edit = QtWidgets.QLineEdit()
            line_edit.setText(str(model_var))
            line_edit.textChanged.connect(callback)
            line_edit.setValidator(validator)

            options_layout.addWidget(label, 0, column)
            options_layout.addWidget(line_edit, 1, column)

        # Axis Combo Box ------------------------------------------------------
        # ----------------------------------------------------------------------
        chain_axis_label = QtWidgets.QLabel('Chain Axis')
        chain_axis_label.setAlignment(QtCore.Qt.AlignCenter)
        self.axis_combo_box = combo_boxes.OptionnalAxisComboBox()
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
    def pre_inter(self):
        return self.controller.pre_inter

    @property
    def post_inter(self):
        return self.controller.post_inter

    def _pre_inter(self, text):
        logger = LOGGER.getLogger('maya_tools.py_tools')
        self.controler.pre_inter = float(text)
        logger.debug('self.controller.pre_inter: {}'.format(
            self.controller.pre_inter))

    def _post_inter(self, text):
        logger = LOGGER.getLogger('maya_tools.py_tools')
        self.controller.post_inter = float(text)
        logger.debug('self.controller.post_inter: {}'.format(
            self.controller.post_inter))

    def _create_skin_proxy(self):
        """Create a skin proxy from the selected joints."""
        logger = LOGGER.getLogger('maya_tools.py_tools')
        selected_items = selection.get_selected_items()
        logger.debug(
            '{} item(s) selected: {}'.format(
                len(selected_items), selected_items))
        logger.debug('self.controller.pre_inter: {}'.format(self.controller.pre_inter))
        logger.debug('self.controller.post_inter: {}'.format(self.controller.post_inter))

        name = maya_name.get_base_name(selected_items[0])
        my_instance = SkinProxyNameInputDialog(name)
        if my_instance.exec_():
            name = my_instance.textValue()

            skin_proxy.create_skin_proxy(
                selected_items,
                pre_inter=self.controller.pre_inter,
                post_inter=self.controller.post_inter,
                name=name,
                main_axis=self.axis_combo_box.get_axis_vec())
