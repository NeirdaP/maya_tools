"""Display Ui Module."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from smks_core.utils.maya import attributes, axes, display, joints
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt import utils, smart_widgets as sw

LOGGER = logging_tools.get_smks_core_logger()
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
        # labels = ('Joint Orient', 'Local Rotation Axes')
        settings = (
            (
                (self.show_jo, 'joint_orient_on'),
                (self.hide_jo, 'joint_orient_off'),
            ),
            (
                (self.show_laxis, 'local_axes_on'),
                (self.hide_laxis, 'local_axes_off'),
            ),
            (
                (self.show_ro, 'rotate_order'),
            ),
            (
                (self._set_normal_display, 'normal_display'),
                (self._set_template_display, 'template_display'),
                (self._set_reference_display, 'reference_display'),
            ),
        )

        btn_layout = None
        for i, sub_group in enumerate(settings):
            btn_layout = QtWidgets.QHBoxLayout()
            btn_layout.setSpacing(0)
            h_layout.addLayout(btn_layout)
            for callback, icon in sub_group:
                button = sw.SmartButton(
                    callback, icon=sw.SmartIcon(icon), label=False)
                btn_layout.addWidget(button)
        # ---------------------------------------------------------------------

        layout.addLayout(h_layout)
        layout.addStretch()

        self.setLayout(layout)

    def show_jo(self):
        """Display Joint Orient Attributes."""
        LOGGER.debug('show_jo')
        attributes.show_items_joint_orient(
            selection.get_selected_joints(), True)

    def hide_jo(self):
        """Hide Joint Orient Attributes."""
        LOGGER.debug('hide_jo')
        attributes.show_items_joint_orient(
            selection.get_selected_joints(), False)

    def show_laxis(self):
        """Display Selected Items' Local Rotation Axes."""
        LOGGER.debug('show_laxis')
        axes.show_items_local_axes(selection.get_selected_transforms())

    def hide_laxis(self):
        """Hide Selected Items' Local Rotation Axes."""
        LOGGER.debug('hide_laxis')
        axes.hide_items_local_axes(selection.get_selected_transforms())

    def _set_draw_style(self, index):
        """Set Selected Joints' Draw Style."""
        LOGGER.debug('index: {}'.format(index))
        selected_joints = selection.get_selected_joints()
        joints.set_draw_style(selected_joints, index)

    def _set_normal_display(self):
        """Set normal display."""
        display.set_items_display_type(
            selection.get_selected_transforms(),
            force=True, ignore_disabled=False, value=0)

    def _set_template_display(self):
        """Set template display."""
        display.set_items_display_type(
            selection.get_selected_transforms(),
            force=True, ignore_disabled=False, value=1)

    def _set_reference_display(self):
        """Set reference display."""
        display.set_items_display_type(
            selection.get_selected_transforms(),
            force=True, ignore_disabled=False, value=2)

    def show_ro(self):
        """
        Set Selected Items' Rotation Order attribute to Visible in the
        ChannelBox and Non-Keyable.
        """
        LOGGER.debug('show_ro')
        attributes.set_items_rotate_order_for_anim(
            selection.get_selected_transforms())
