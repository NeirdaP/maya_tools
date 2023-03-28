import pprint

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum

from qtpy.QtWidgets import QDialog
from qtpy.QtWidgets import QVBoxLayout
from qtpy.QtWidgets import QGridLayout
from qtpy.QtWidgets import QLabel
from qtpy.QtWidgets import QCheckBox
from qtpy.QtWidgets import QSpinBox
from smks_core.logging import LOGGER
from supa.lib.py_tools.qt.combo_boxes import AxisComboBox, SidesComboBox
from supa.lib.py_tools.qt.smart_widgets import SmartIcon, SmartButton


class SetParametersDialog(QDialog):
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

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()

        self.pymel_limb_label = QLabel()

        self.separator = QLabel(' ')

        self.widgets = {
            AttributesEnum.SIDE: SidesComboBox,
            AttributesEnum.SEGMENTS: QSpinBox,
            AttributesEnum.FK: QCheckBox,
            AttributesEnum.IK: QCheckBox,
            AttributesEnum.ORIENT_SWITCH: QCheckBox,
            AttributesEnum.RIBBON: QCheckBox,
            AttributesEnum.AIM_VECTOR: AxisComboBox,
            AttributesEnum.UP_VECTOR: AxisComboBox,
            AttributesEnum.AUTO_FOLLOW: QCheckBox,
        }
        LOGGER.info(
            f'AttributesEnum.USER_SETTINGS: {AttributesEnum.USER_SETTINGS}')
        for i, attribute in enumerate(AttributesEnum.USER_SETTINGS):
            widget_type = self.widgets.get(attribute)
            if not widget_type:
                raise RuntimeError(f'Expected a widget_type from attribute '
                                   f'{attribute}, got: {widget_type}.')
            widget = widget_type()
            grid_layout.addWidget(QLabel(attribute), i, 0)
            grid_layout.addWidget(widget, i, 1)
            self.widgets[attribute] = widget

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

    # @property
    # def side(self):
    #     return self.side_combo_box.get()

    # @property
    # def aim_vector(self):
    #     return self.aim_vector_combo_box.get_axis_vec()
    #
    # @property
    # def up_vector(self):
    #     return self.up_vector_combo_box.get_axis_vec()

    # @property
    # def segments(self):
    #     return self.segments_spin_box.value()
    #
    # @property
    # def fk(self):
    #     return self.ik_fk_check.isChecked()
    #
    # @property
    # def ik(self):
    #     return self.ik_fk_check.isChecked()
    #
    # @property
    # def orient_switch(self):
    #     return self.orient_switch_check.isChecked()
    #
    # @property
    # def ribbon(self):
    #     return self.ribbon_check_box.isChecked()

    @staticmethod
    def _get_widget_value(widget):
        if isinstance(widget, SidesComboBox):
            return widget.get()
        elif isinstance(widget, AxisComboBox):
            return widget.get_axis_vec()
        elif isinstance(widget, QSpinBox):
            return widget.value()
        elif isinstance(widget, QCheckBox):
            return widget.isChecked()
        else:
            raise ValueError(f'Unable to get value from widget {widget}.')

    @staticmethod
    def _set_widget_value(widget, value):
        LOGGER.info(f'Setting widget {widget} ({type(widget)}) value '
                    f'{value}...')
        # if hasattr(widget, 'set_current_axis'):
        if isinstance(widget, AxisComboBox):
            return widget.set_current_axis(value)
        # elif hasattr(widget, 'setCurrentText'):
        elif isinstance(widget, SidesComboBox):
            value = value.capitalize()
            return widget.setCurrentText(value)
        # elif hasattr(widget, 'setValue'):
        elif isinstance(widget, QSpinBox):
            return widget.setValue(value)
        # elif hasattr(widget, 'setChecked'):
        elif isinstance(widget, QCheckBox):
            return widget.setChecked(value)
        else:
            raise ValueError(f'Unable to set value {value} for widget'
                             f' {widget}.')

    def _validate_params(self):
        """
        :return: index of the selected item among self.items (independent of
        filtering)
        :rtype: int
        """
        attributes_dict = {}
        for attribute in AttributesEnum.USER_SETTINGS:
            widget = self.widgets.get(attribute)
            attributes_dict[attribute] = self._get_widget_value(widget)

        self.model.user_attributes_dict.update(attributes_dict)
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
        attributes_dict = self.controller.asset_controller\
            .get_limb_user_setting_attributes_dict(target_pymel_limb)

        LOGGER.info('attributes_dict:')
        pprint.pprint(attributes_dict)

        # update the dialog from pymel_limb's info
        self.pymel_limb_label.setText(str(target_pymel_limb))

        # self.side_combo_box.setCurrentText(attributes_dict.get(
        #     AttributesEnum.SIDE).capitalize())
        # self.segments_spin_box.setValue(attributes_dict.get(
        #     AttributesEnum.SEGMENTS))
        # self.fk_check.setChecked(attributes_dict.get(AttributesEnum.FK))
        # self.ik_check.setChecked(attributes_dict.get(AttributesEnum.IK))
        # self.orient_switch_check.setChecked(attributes_dict.get(
        #     AttributesEnum.ORIENT_SWITCH))
        # self.ribbon_check_box.setChecked(attributes_dict.get(
        #     AttributesEnum.RIBBON))
        # self.aim_vector_combo_box.set_current_axis(attributes_dict.get(
        #     AttributesEnum.AIM_VECTOR))
        # self.up_vector_combo_box.set_current_axis(attributes_dict.get(
        #     AttributesEnum.UP_VECTOR))
        for attribute, value in attributes_dict.items():
            self._set_widget_value(self.widgets.get(attribute), value)

    def set_controller(self, controller):
        self._controller = controller
        self._model = self.controller.model.limbs

        hovered_pymel_limbs = self.model.hovered_pymel_limbs
        LOGGER.debug(f'hovered_pymel_limbs: {hovered_pymel_limbs}')
        self.model.set_target_pymel_limbs(hovered_pymel_limbs)
        self._set_default_values()
