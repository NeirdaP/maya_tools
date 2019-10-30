import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.maya import joints, selection, axes, attributes
from supa.tools.lib.py_tools.qt import utils, smart_widgets as sw

# reload(joints)
# reload(selection)
# reload(axes)
# reload(attributes)
# reload(utils)
# reload(sw)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class DisplayUi(QtWidgets.QWidget):
    """Joints Tools."""

    def __init__(self, model=None, parent=None):
        """Constructor."""
        super(DisplayUi, self).__init__(parent=parent)

        self.model = model

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QtWidgets.QHBoxLayout()

        # Draw Style ----------------------------------------------------------
        callback = self._set_draw_style
        draw_style_combo_box = QtWidgets.QComboBox()
        draw_style_combo_box.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        draw_style_combo_box.addItems(('Bone', 'Multi-child as Box', 'None'))
        draw_style_combo_box.activated.connect(callback)
        draw_style_combo_box.setToolTip(utils.get_tool_tip(callback))

        h_layout.addWidget(draw_style_combo_box)
        # ---------------------------------------------------------------------

        # Dispaly Functions ---------------------------------------------------
        labels = ('Joint Orient', 'Local Rotation Axes')
        settings = (
            (self.show_jo, 'joint_orient_on'),
            (self.hide_jo, 'joint_orient_off'),
            (self.show_laxis, 'local_axes_on'),
            (self.hide_laxis, 'local_axes_off'),
        )

        btn_layout = None
        for i, (callback, icon) in enumerate(settings):
            if not i % 2:
                btn_layout = QtWidgets.QHBoxLayout()
                btn_layout.setSpacing(0)
                h_layout.addLayout(btn_layout)
                btn_label = 'Show'
                btn_color = 'lightgreen'
            else:
                btn_label = 'Hide'
                btn_color = 'salmon'
            button = QtWidgets.QPushButton(btn_label)
            if icon:
                button = sw.SmartButton(
                    callback, icon=sw.SmartIcon(icon), label=False)
            else:
                button = sw.SmartButton(callback)
            btn_layout.addWidget(button)
        # ---------------------------------------------------------------------

        layout.addLayout(h_layout)
        layout.addStretch()

        self.setLayout(layout)

    def show_jo(self):
        """Display Joint Orient Attributes."""
        logging.debug('show_jo')
        attributes.show_items_joint_orient(
            selection.get_selected_joints(), True)

    def hide_jo(self):
        """Hide Joint Orient Attributes."""
        logging.debug('hide_jo')
        attributes.show_items_joint_orient(
            selection.get_selected_joints(), False)

    def show_laxis(self):
        """Display Selected Items' Local Rotation Axes."""
        logging.debug('show_laxis')
        axes.show_items_local_axes(selection.get_selected_transforms())

    def hide_laxis(self):
        """Hide Selected Items' Local Rotation Axes."""
        logging.debug('hide_laxis')
        axes.hide_items_local_axes(selection.get_selected_transforms())

    def _set_draw_style(self, index):
        """Set Selected Joints' Draw Style."""
        logging.debug('index: {}'.format(index))
        selected_joints = selection.get_selected_joints()
        joints.set_draw_style(selected_joints, index)
