import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.maya import joints, selection, axes, attributes
from supa.tools.lib.py_tools.qt import smart_widgets as sw

reload(joints)
reload(selection)
reload(axes)
reload(attributes)
reload(sw)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class JointsUi(QtWidgets.QWidget):
    '''Joints Tools'''
    def __init__(self, model=None, parent=None):

        super(JointsUi, self).__init__(parent=parent)

        self.model = model

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        grid_layout = QtWidgets.QGridLayout()

        # Draw Style ----------------------------------------------------------
        draw_style_label = QtWidgets.QLabel('Set Draw Style')
        draw_style_label.setToolTip("Set selected bones' draw style")
        draw_style_label.setAlignment(QtCore.Qt.AlignCenter)

        draw_style_combo_box = QtWidgets.QComboBox()
        draw_style_combo_box.addItems(('Bone', 'Multi-child as Box', 'None'))
        draw_style_combo_box.activated.connect(self.set_draw_style)

        grid_layout.addWidget(draw_style_label, 0, 0)
        grid_layout.addWidget(draw_style_combo_box, 1, 0)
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
        label_idx = 0
        for i, (callback, icon) in enumerate(settings):
            if not i % 2:
                label = QtWidgets.QLabel(labels[label_idx])
                label_idx += 1
                label.setAlignment(QtCore.Qt.AlignCenter)
                btn_layout = QtWidgets.QHBoxLayout()
                btn_layout.setSpacing(0)
                grid_layout.addWidget(label, 0, i + 1)
                grid_layout.addLayout(btn_layout, 1, i + 1)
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

        layout.addLayout(grid_layout)
        layout.addStretch()

        self.setLayout(layout)

    def show_jo(self):
        logging.debug('show_jo')
        attributes.show_items_joint_orient(
            selection.get_selected_joints(), True)

    def hide_jo(self):
        logging.debug('hide_jo')
        attributes.show_items_joint_orient(
            selection.get_selected_joints(), False)

    def show_laxis(self):
        logging.debug('show_laxis')
        axes.show_items_local_axes(selection.get_selected_transforms())

    def hide_laxis(self):
        logging.debug('hide_laxis')
        axes.hide_items_local_axes(selection.get_selected_transforms())

    def set_draw_style(self, index):
        logging.debug('index: {}'.format(index))
        selected_joints = selection.get_selected_joints()
        joints.set_draw_style(selected_joints, index)
