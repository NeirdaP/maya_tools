"""Reset Attributes Ui."""
from qtpy.QtWidgets import QGridLayout, QVBoxLayout, QCheckBox

from supa.lib.py_tools.qt.dialogs.maya_dialog import MayaDialog
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon

BASE_XFORMS = 'trs'
AXES = 'xyz'
XFORMS_DICT = {'t': 'translate', 'r': 'rotate', 's': 'scale'}


class ResetAttributesModel(object):
    """Reset Attributes UI."""

    def __init__(self):
        """Constructor."""
        super().__init__()
        self.ignored_xforms = str(BASE_XFORMS)
        self.exceptions = []


class ResetAttributesDialog(MayaDialog):
    """Reset Attributes UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Dialog'

    def __init__(self, model):
        """Constructor."""
        super().__init__()
        self._controller = None

        self._model = model

        self.setLayout(QGridLayout())
        self.layout().setContentsMargins(10, 10, 10, 10)

        # self.check_boxes = []
        check_boxes_layout = QVBoxLayout()

        self.t_checkbox = QCheckBox('Translates')
        check_boxes_layout.addWidget(self.t_checkbox)

        self.r_checkbox = QCheckBox('Rotates')
        check_boxes_layout.addWidget(self.r_checkbox)

        self.s_checkbox = QCheckBox('Scales')
        check_boxes_layout.addWidget(self.s_checkbox)

        self.user_defined_checkbox = QCheckBox('User defined')
        check_boxes_layout.addWidget(self.user_defined_checkbox)

        # for channel in BASE_XFORMS:
        #     check_box = QtWidgets.QCheckBox(channel)
        #     check_boxes_layout.addWidget(check_box)
        #     self.check_boxes.append(check_box)
        # self.t_checkbox, self.r_check_box, self.s_checkbox = self.check_boxes
        # # check_boxes_layout.addStretch(10)

        self.layout().addLayout(check_boxes_layout, 0, 0)
        self.reset_attr_btn = SmartButton(icon=SmartIcon('reset_attributes'),
                                          label=-1)
        self.layout().addWidget(self.reset_attr_btn)

        self._init_ui()

    @property
    def model(self):
        return self._model

    def set_controller(self, controller):
        self._controller = controller
        self.reset_attr_btn.subscribe(controller.reset_attributes)

    def _init_ui(self):
        # LOGGER.debug(
        #     'self.models.ignored_xforms: {}'.format(self.models.ignored_xforms))
        # for check_box, xform_short in zip(self.check_boxes, BASE_XFORMS):
        #     state = (1 - int(xform_short in self.models.ignored_xforms))
        #     LOGGER.debug('setting check_box {} at state {}'.format(
        #         check_box.text(), state))
        #     check_box.setChecked(state)

        # LOGGER.debug(
        #     'self._get_ignored_xforms(): {}'.format(
        #         self._get_ignored_xforms()))
        # for check_box in self.check_boxes:
        #     check_box.stateChanged.connect(self._update_ignored_xforms)
        # LOGGER.debug(
        #     'self._get_ignored_xforms(): {}'.format(
        #         self._get_ignored_xforms()))
        self.t_checkbox.setChecked(True)
        self.r_checkbox.setChecked(True)
        self.s_checkbox.setChecked(True)
        self.user_defined_checkbox.setChecked(True)

    # QPushButton clicked callbacks

    # def _update_ignored_xforms(self):
    #     self.models.ignored_xforms = ''
    #     for xform_short, check_box in zip(BASE_XFORMS, self.check_boxes):
    #         self.models.ignored_xforms += (
    #             xform_short * (1 - int(check_box.isChecked()))
    #         )
    #     LOGGER.debug('self.models.ignored_xforms are now: {}'.format(
    #         self.models.ignored_xforms))

    # def _get_exceptions(self):
    #     return self.models.exceptions + self.ignored_channels()

    # QCheckBox stateChanged callbacks
    # @decorators.notify_user



class ResetAttributesRigDialog(ResetAttributesDialog):
    """Reset Attributes UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Rig_Dialog'

    def __init__(self, model):
        """Constructor."""
        super().__init__(model=model)

        buttons_layout = QVBoxLayout()

        self.query_reset_data_btn = SmartButton(icon=SmartIcon('query'),
                                                label=False)
        self.store_reset_data_btn = SmartButton(icon=SmartIcon('store'),
                                                label=False)
        buttons_layout.addWidget(self.store_reset_data_btn)
        buttons_layout.addWidget(self.store_reset_data_btn)

        self.layout().addLayout(buttons_layout, 0, 1)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.store_reset_data_btn.subscribe(controller.store_reset_data)
        self.query_reset_data_btn.subscribe(controller.query_reset_data)

