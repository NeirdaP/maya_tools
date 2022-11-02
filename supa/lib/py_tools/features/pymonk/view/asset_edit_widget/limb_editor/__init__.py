from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets, QtGui, QtCore
from supa.lib.py_tools.features.pymonk.view import buttons
from . import dev_panel


class LimbEditor(QtWidgets.QWidget):
    """LimbEditor Class."""

    def __init__(self, *args, **kwargs):
        super(LimbEditor, self).__init__(*args, **kwargs)

        self._controller = None

        # Controls ------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # Selected node's parent ----------------------------------------------
        parent_group = QtWidgets.QGroupBox('Parent')
        parent_layout = QtWidgets.QVBoxLayout()

        self.selected_node_parent_btn = buttons.RoundButton(
            self._select_parent)
        self.selected_node_parent_btn.setFlat(True)
        parent_layout.addWidget(self.selected_node_parent_btn)
        parent_group.setLayout(parent_layout)

        # Selected Node -------------------------------------------------------
        self.last_selected_node_btn = buttons.RoundButton(
            self._fit_last_selected)
        self.last_selected_node_btn.setFlat(True)

        last_limb_group = QtWidgets.QGroupBox('Last selected limb')
        last_limb_layout = QtWidgets.QVBoxLayout()
        last_limb_layout.addWidget(self.last_selected_node_btn)

        attributes = (
            'global_index', 'children', 'side', 'increment', 'segments')
        attributes_layout = QtWidgets.QGridLayout()
        attributes_layout.setColumnStretch(1, 1)
        self.attribute_dict = {}
        for row, attribute in enumerate(attributes):
            label = QtWidgets.QLabel('')
            label.setAlignment(QtCore.Qt.AlignCenter)
            attributes_layout.addWidget(QtWidgets.QLabel(attribute), row, 0)
            attributes_layout.addWidget(label, row, 1)
            self.attribute_dict[attribute] = label
        last_limb_layout.addLayout(attributes_layout)

        last_limb_group.setLayout(last_limb_layout)

        layout.addWidget(parent_group)
        layout.addWidget(last_limb_group)
        layout.addStretch()
        # Dev Layout
        # layout.addWidget(dev_panel.DevPanel(self.controller))
        self.setLayout(layout)

    @property
    def controller(self):
        return self._controller

    # def init_selected_limb_buttons(self):
    #     """
    #
    #     :return:
    #     """
    #     self.controller.set_current_limbs([])

    # QPushButton clicked callbacks -------------------------------------------
    def _set_segments(self, value):
        """Set Limb segments Value."""
        if value < 1:
            raise ValueError('Segments value cannot be inferior to 1.')
        self.controller.set_limb_segments(value)

    def _set_type(self, _type):
        """Set Limb segments Value."""
        self.controller.set_limb_type(_type)

    def _update_last_selected_btn(self, last_limb):
        """Update text and color of the last selected limb button."""
        color = ''
        name = ''
        if last_limb:
            LOGGER.info("Querying last_limb '{}' color and name...".format(
                last_limb))
            color = self.controller.get_limb_color(last_limb)
            name = self.controller.get_limb_name(last_limb)
        self.last_selected_node_btn.bg_color = color
        self.last_selected_node_btn.tx_color = QtCore.Qt.black
        self.last_selected_node_btn.setText(name)

    def _update_selected_node_parent_btn(self, parent):
        """Update text and color of the last selected limb button."""
        color = ''
        name = ''
        if parent:
            LOGGER.debug("Querying parent '{}' color...".format(parent))
            # color = self.controller.get_limb_color(parent)
            color = parent.color.get()
            # name = self.controller.get_limb_name(parent)
            name = parent.nodeName().capitalize()
        self.selected_node_parent_btn.bg_color = color
        self.selected_node_parent_btn.tx_color = QtCore.Qt.black
        self.selected_node_parent_btn.setText(name)

    def _update_limb_attributes(self, last_dict):
        for attribute, label in self.attribute_dict.items():
            text = str(last_dict.get(attribute, None))
            label.setText(text)
            color = QtGui.QColor(*self.controller.COLOR_DICT.get('green'))
            if text == 'None':
                color = QtGui.QColor(*self.controller.COLOR_DICT.get('orange'))
            palette = QtGui.QPalette()
            palette.setColor(QtGui.QPalette.WindowText, color)
            label.setPalette(palette)

    def _select_parent(self):
        raise NotImplementedError('Yet to be implemented.')

    def _fit_last_selected(self):
        raise NotImplementedError('Yet to be implemented.')

    def set_current_limbs(self, selected_limbs, limbs_dict):
        """set current selection and update widgets accordingly."""
        limb_names = []
        LOGGER.debug('Getting limb_names...')
        for limb in selected_limbs:
            LOGGER.debug('{}- {}'.format(SPACE, limb))
            limb_name = limb.nodeName()
            LOGGER.debug('{}limb_name: {}'.format(SPACE * 2, limb_name))
            limb_names.append(limb_name)
        LOGGER.debug('limb_names: {}'.format(limb_names))

        last_limb = ''
        last_limb_dict = {}
        if selected_limbs:
            last_limb = selected_limbs[-1]
            last_limb_dict = limbs_dict.get(last_limb)

        last_limb_parent = None
        if last_limb:
            last_limb_parent = last_limb.getParent()

        self._update_selected_node_parent_btn(last_limb_parent)
        self._update_limb_attributes(last_limb_dict)
        self._update_last_selected_btn(last_limb)

    def set_controller(self, controller):
        self._controller = controller
