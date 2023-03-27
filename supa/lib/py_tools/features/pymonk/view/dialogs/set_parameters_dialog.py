import pprint

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum

from qtpy import QtWidgets
from smks_core.logging import LOGGER
from supa.lib.py_tools.qt.combo_boxes import AxisComboBox, SidesComboBox
from supa.lib.py_tools.qt.smart_widgets import SmartIcon, SmartButton


class SetParametersDialog(QtWidgets.QDialog):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """
    def __init__(self, *args, **kwargs):
        super(SetParametersDialog, self).__init__(*args, **kwargs)
        self._controller = None
        self._model = None

        self.setWindowTitle('Limb settings dialog')

        self.setLayout(QtWidgets.QVBoxLayout())

        grid_layout = QtWidgets.QGridLayout()

        self.pymel_limb_label = QtWidgets.QLabel()

        self.separator = QtWidgets.QLabel(' ')

        self.side_combo_box = SidesComboBox()
        self.segments_spin_box = QtWidgets.QSpinBox()
        self.ik_fk_check = QtWidgets.QCheckBox()
        self.orient_switch_check = QtWidgets.QCheckBox()
        self.ribbon_check_box = QtWidgets.QCheckBox()
        self.aim_vector_combo_box = AxisComboBox()
        self.up_vector_combo_box = AxisComboBox()

        widgets = {
            AttributesEnum.SIDE: self.side_combo_box,
            AttributesEnum.SEGMENTS: self.segments_spin_box,
            AttributesEnum.FK: self.fk_check,
            AttributesEnum.IK: self.ik_check,
            AttributesEnum.ORIENT_SWITCH: self.orient_switch_check,
            AttributesEnum.RIBBON: self.ribbon_check_box,
            AttributesEnum.AIM_VECTOR: self.aim_vector_combo_box,
            AttributesEnum.UP_VECTOR: self.up_vector_combo_box
        }
        LOGGER.info(
            f'AttributesEnum.USER_SETTINGS: {AttributesEnum.USER_SETTINGS}')
        for i, label in enumerate(AttributesEnum.USER_SETTINGS):
            widget = widgets.get(label)
            grid_layout.addWidget(QtWidgets.QLabel(label), i, 0)
            grid_layout.addWidget(widget, i, 1)

        self.validate_button = SmartButton(self._validate_params,
                                           icon=SmartIcon('check'))

        self.layout().addWidget(self.pymel_limb_label)
        self.layout().addWidget(self.separator)
        self.layout().addLayout(grid_layout)
        self.layout().addWidget(self.validate_button)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    @property
    def side(self):
        return self.side_combo_box.get()

    @property
    def aim_vector(self):
        return self.aim_vector_combo_box.get_axis_vec()

    @property
    def up_vector(self):
        return self.up_vector_combo_box.get_axis_vec()

    @property
    def segments(self):
        return self.segments_spin_box.value()

    @property
    def ik_fk(self):
        return self.ik_fk_check.isChecked()

    @property
    def orient_switch(self):
        return self.orient_switch_check.isChecked()

    @property
    def ribbon(self):
        return self.ribbon_check_box.isChecked()

    def _validate_params(self):
        """
        :return: index of the selected item among self.items (independent of
        filtering)
        :rtype: int
        """
        self.model.user_attributes_dict = {
            AttributesEnum.SIDE: self.side,
            AttributesEnum.SEGMENTS: self.segments,
            AttributesEnum.FK: self.fk,
            AttributesEnum.IK: self.ik,
            AttributesEnum.ORIENT_SWITCH: self.orient_switch,
            AttributesEnum.RIBBON: self.ribbon,
            AttributesEnum.AIM_VECTOR: self.aim_vector,
            AttributesEnum.UP_VECTOR: self.up_vector,
        }
        self.done(1)

    @property
    def target_pymel_limb(self):
        """
        Get target_pymel_limb from model
        :return: target PymelLimb
        :rtype: PymelLimb
        """
        LOGGER.debug('Getting self.model.target_pymel_limbs...')
        target_pymel_limbs = list(self.model.target_pymel_limbs)
        if not target_pymel_limbs:
            raise IndexError(f'Expected a list with 1 target_pymel_limb, '
                             f'got {target_pymel_limbs}')
        if len(target_pymel_limbs) > 1:
            raise RuntimeError(f'Expected a single target_pymel_limb, '
                               f'got {len(target_pymel_limbs)}')
        return target_pymel_limbs[0]

    def _set_default_values(self):
        """
        Set widget's starting values base on target_pymel_limb
        """

        target_pymel_limb = self.target_pymel_limb
        attributes_dict = \
            self.controller.asset_controller\
                .get_limb_user_setting_attributes_dict(target_pymel_limb)

        LOGGER.info('attributes_dict:')
        pprint.pprint(attributes_dict)

        # update the dialog from pymel_limb's info
        self.pymel_limb_label.setText(str(target_pymel_limb))

        self.side_combo_box.setCurrentText(attributes_dict.get(
            AttributesEnum.SIDE).capitalize())
        self.segments_spin_box.setValue(attributes_dict.get(
            AttributesEnum.SEGMENTS))
        self.fk_check.setChecked(attributes_dict.get(AttributesEnum.FK))
        self.ik_check.setChecked(attributes_dict.get(AttributesEnum.IK))
        self.orient_switch_check.setChecked(attributes_dict.get(
            AttributesEnum.ORIENT_SWITCH))
        self.ribbon_check_box.setChecked(attributes_dict.get(
            AttributesEnum.RIBBON))
        self.aim_vector_combo_box.set_current_axis(attributes_dict.get(
            AttributesEnum.AIM_VECTOR))
        self.up_vector_combo_box.set_current_axis(attributes_dict.get(
            AttributesEnum.UP_VECTOR))

    def set_controller(self, controller):
        self._controller = controller
        self._model = self.controller.model.limbs

        hovered_pymel_limbs = self.model.hovered_pymel_limbs
        LOGGER.debug(f'hovered_pymel_limbs: {hovered_pymel_limbs}')
        self.model.set_target_pymel_limbs(hovered_pymel_limbs)
        self._set_default_values()
