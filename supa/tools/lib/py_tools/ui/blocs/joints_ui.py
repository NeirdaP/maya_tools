import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.maya import joints, selection, axes, attributes

reload(joints)
reload(selection)
reload(axes)
reload(attributes)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class JointsUi(QtWidgets.QWidget):
    def __init__(self, model=None, parent=None):

        super(JointsUi, self).__init__(parent=parent)

        self.model = model

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        # Draw Style ----------------------------------------------------------
        draw_style_layout = QtWidgets.QHBoxLayout()

        draw_style_label = QtWidgets.QLabel('Set Draw Style')
        draw_style_label.setToolTip("Set selected bones' draw style")

        draw_style_combo_box = QtWidgets.QComboBox()
        draw_style_combo_box.addItems(('Bone', 'Multi-child as Box', 'None'))
        draw_style_combo_box.activated.connect(self.set_draw_style)

        draw_style_layout.addWidget(draw_style_label)
        draw_style_layout.addWidget(draw_style_combo_box)
        draw_style_layout.addStretch()
        # ---------------------------------------------------------------------

        # Dispaly Functions ---------------------------------------------------
        labels = ('Joint Orient', 'Local Rotation Axes')
        callbacks = (
            self.show_jo,
            self.hide_jo,
            self.show_laxis,
            self.hide_laxis,
        )

        display_items_layout = QtWidgets.QGridLayout()

        btn_layout = None
        label_idx = 0
        for i, callback in enumerate(callbacks):
            if not i % 2:
                label = QtWidgets.QLabel(labels[label_idx])
                label_idx += 1
                label.setAlignment(QtCore.Qt.AlignCenter)
                btn_layout = QtWidgets.QHBoxLayout()
                btn_layout.setSpacing(0)
                display_items_layout.addWidget(label, 0, i)
                display_items_layout.addLayout(btn_layout, 1, i)
                btn_label = 'Show'
                btn_color = 'lightgreen'
            else:
                btn_label = 'Hide'
                btn_color = 'salmon'
            button = QtWidgets.QPushButton(btn_label)
            button.setStyleSheet('QPushButton {color: %s;}' % (btn_color))
            button.clicked.connect(callback)
            btn_layout.addWidget(button)
        # ---------------------------------------------------------------------

        layout.addLayout(draw_style_layout)
        layout.addLayout(display_items_layout)

        self.setLayout(layout)

    def show_jo(self):
        logger = logging.getLogger('show_jo')
        logger.setLevel(logging.DEBUG)
        logger.debug('show_jo')
        attributes.show_items_joint_orient(
            selection.get_selected_joints(), True)

    def hide_jo(self):
        logger = logging.getLogger('hide_jo')
        logger.setLevel(logging.DEBUG)
        logger.debug('hide_jo')
        attributes.show_items_joint_orient(
            selection.get_selected_joints(), False)

    def show_laxis(self):
        logger = logging.getLogger('show_laxis')
        logger.setLevel(logging.DEBUG)
        logger.debug('show_laxis')
        axes.show_items_local_axes(selection.get_selected_joints())

    def hide_laxis(self):
        logger = logging.getLogger('hide_laxis')
        logger.setLevel(logging.DEBUG)
        logger.debug('hide_laxis')
        axes.hide_items_local_axes(selection.get_selected_joints())

    def set_draw_style(self, index):
        logger = logging.getLogger('set_draw_style')
        logger.setLevel(logging.DEBUG)
        logger.debug('index: {}'.format(index))
        selected_joints = selection.get_selected_joints()
        joints.set_draw_style(selected_joints, index)
