from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum

from qtpy import QtWidgets
from smks_core.logging import LOGGER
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

        self.segments_spin_box = QtWidgets.QSpinBox()
        self.ik_fk_check = QtWidgets.QCheckBox()
        self.orient_switch_check = QtWidgets.QCheckBox()
        self.ribbon_check_box = QtWidgets.QCheckBox()

        settings = (
            ('segments', self.segments_spin_box),
            ('IK_FK', self.ik_fk_check),
            ('orient switch', self.orient_switch_check),
            ('ribbon', self.ribbon_check_box),
        )
        for i, (label, widget) in enumerate(settings):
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

    def _validate_params(self):
        """
        :return: index of the selected item among self.items (independent of
        filtering)
        :rtype: int
        """
        self.model.user_attributes_dict = {
            AttributesEnum.SEGMENTS: (self.segments_spin_box.value()),
            AttributesEnum.IK_FK: (self.ik_fk_check.isChecked()),
            AttributesEnum.ORIENT_SWITCH: (self.orient_switch_check.isChecked()),
            AttributesEnum.RIBBON: (self.ribbon_check_box.isChecked()),
        }
        self.done(1)

    def set_controller(self, controller):
        self._controller = controller
        self._model = self.controller.model.limbs

        hovered_pymel_limbs = self.model.hovered_pymel_limbs
        LOGGER.debug(f'hovered_pymel_limbs: {hovered_pymel_limbs}')
        self.model.set_target_pymel_limbs(hovered_pymel_limbs)

        # get target_pymel_limb from model
        LOGGER.debug('Getting self.model.target_pymel_limbs...')

        target_pymel_limbs = list(self.model.target_pymel_limbs)
        if not target_pymel_limbs:
            raise IndexError(f'Expected a list with 1 target_pymel_limb, '
                             f'got {target_pymel_limbs}')
        if len(target_pymel_limbs) > 1:
            raise RuntimeError(f'Expected a single target_pymel_limb, '
                               f'got {len(target_pymel_limbs)}')
        target_pymel_limb = target_pymel_limbs[0]
        attributes_dict = \
            self.controller.asset_controller.get_settable_attributes_dict(
                target_pymel_limb)

        # update the dialog from pymel_limb's info
        self.pymel_limb_label.setText(str(target_pymel_limb))
        self.segments_spin_box.setValue(attributes_dict.get(
            AttributesEnum.SEGMENTS))
        self.ik_fk_check.setChecked(attributes_dict.get(AttributesEnum.IK_FK))
        self.orient_switch_check.setChecked(attributes_dict.get(
            AttributesEnum.ORIENT_SWITCH))
        self.ribbon_check_box.setChecked(attributes_dict.get(
            AttributesEnum.RIBBON))
