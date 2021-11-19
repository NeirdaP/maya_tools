from smks_core.utils.python import logging_tools
import maya.cmds as cmds
from qtpy import QtWidgets
from supa.lib.py_tools.qt import _dockable_ui


def change_rotate_orders(ctrl, config, tilt, twist, connectJnt):
    """
    :param controller: controller on which rotate order should be changed
    (string)
    :param config: Controller case chosen by user among a choice of (2/3)
    (Float)
        0 => everything except shoulders
        1 => shoulders
    :param twist: twist axis (string)
    :param tilt: tilt axis (string)
    :param connectJnt: activate joint rotateOrder connection
    :return: changed_rotate_orders
    :rtype: list
    """

    # check that tilt != twist
    if (tilt == twist):
        message = "tilt and twist have to be different axis"
        LOGGER.error(message)
        raise RuntimeError(message)

    if (cmds.nodeType(ctrl, api=True) != 'kTransform' and cmds.nodeType(
            ctrl, api=True) != 'kJoint'):
        message = "controller has to be a transform or a joint"
        LOGGER.error(message)
        raise RuntimeError(message)

    # Define Swing
    swing = 'xyz'
    swing = swing.replace(twist, '')
    swing = swing.replace(tilt, '')

    # Get rotate order from config specifyed by user
    if (config == 0):
        changed_rotate_orders = tilt + swing + twist
    else:
        changed_rotate_orders = twist + swing + tilt
    if connectJnt:
        # Check rotate output connections
        ctrlRotCon = cmds.listConnections(ctrl + '.rotate')

        if ctrlRotCon is not None:
            ctrlJnt = cmds.listConnections(ctrlRotCon[0])
            if ctrlJnt is not None:

                if (cmds.nodeType(ctrlJnt[0], api=True) == 'kJoint'):

                    # If constraint to jnt then link their RO
                    cmds.connectAttr(
                        ctrl + '.rotateOrder', ctrlJnt[0] + '.rotateOrder')

    # apply rotate order
    cmds.xform(ctrl, p=True, roo=changed_rotate_orders)

    LOGGER.info("rotation order changed")
    return changed_rotate_orders


def get_selection(self):
    return cmds.ls(sl=True)[0]


class RotationOrderDialog(_dockable_ui.DockableDialog):
    ui_name = 'RotationOrderDialog'

    def __init__(self, args=[], kwargs={}):
        super(RotationOrderDialog, self).__init__(*args, **kwargs)

        self.setWindowTitle('Rotation order tool')

        self.setLayout(QtWidgets.QVBoxLayout())
        self.resize(300, 100)

        main_layout = QtWidgets.QVBoxLayout()

        self.layout().addLayout(main_layout)

        main_layout.addWidget(QtWidgets.QLabel('Controller : '))

        ctrl_select_layout = QtWidgets.QHBoxLayout()
        main_layout.layout().addLayout(ctrl_select_layout)
        ctrl_name_lineEdit = QtWidgets.QLineEdit()
        ctrl_select_layout.addWidget(ctrl_name_lineEdit)
        button_select_ctrl = QtWidgets.QPushButton('Select')
        ctrl_select_layout.addWidget(button_select_ctrl)
        self.ctrl_name_lineEdit = ctrl_name_lineEdit
        button_select_ctrl.clicked.connect(self._select_ctrl)

        main_layout.addWidget(QtWidgets.QLabel('Controller type : '))
        ctrl_type_box = QtWidgets.QComboBox()
        ctrl_type_box.addItems(['Other', 'Shoulder'])
        main_layout.addWidget(ctrl_type_box)
        self.ctrl_type_box = ctrl_type_box

        axe_select_layout = QtWidgets.QGridLayout()
        main_layout.layout().addLayout(axe_select_layout)
        axe_select_layout.addWidget(QtWidgets.QLabel('Tilt axe : '), 1, 1)
        tilt_box = QtWidgets.QComboBox()
        tilt_box.addItems(['x', 'y', 'z'])
        axe_select_layout.addWidget(tilt_box, 2, 1)
        self.tilt_box = tilt_box

        twist_box = QtWidgets.QComboBox()
        twist_box.addItems(['x', 'y', 'z'])
        axe_select_layout.addWidget(QtWidgets.QLabel('Twist axe : '), 1, 2)
        axe_select_layout.addWidget(twist_box, 2, 2)
        self.twist_box = twist_box

        connect_jnt_box = QtWidgets.QCheckBox(
            'Connect to constrained joint')
        main_layout.addWidget(connect_jnt_box)
        connect_jnt_box.nextCheckState()
        self.connect_jnt_box = connect_jnt_box

        apply_button = QtWidgets.QPushButton('Apply')
        main_layout.addWidget(apply_button)
        apply_button.clicked.connect(self._change_rotate_orders)

    def _change_rotate_orders(self):
        change_rotate_orders(
            ctrl=self.ctrl_name_lineEdit.text(),
            config=self.ctrl_type_box.currentIndex(),
            tilt=self.tilt_box.currentText(),
            twist=self.twist_box.currentText(),
            connectJnt=self.connect_jnt_box.isChecked())

    def _select_ctrl(self):
        self.ctrl_name_lineEdit.clear()
        self.ctrl_name_lineEdit.insert(get_selection())


if __name__ == "__main__":
    dialog_instance = RotationOrderDialog()
    dialog_instance.show()
