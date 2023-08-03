"""Reset Attributes Ui."""
from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import decorators
from smks_core.utils.maya import selection
from smks_core.rigging import reset_attributes


BASE_XFORMS = 'trs'
AXES = 'xyz'
XFORMS_DICT = {'t': 'translate', 'r': 'rotate', 's': 'scale'}


class ResetAttributesModel(object):
    """Reset Attributes UI."""

    def __init__(self):
        """Constructor."""
        super(ResetAttributesModel, self).__init__()
        self.ignored_xforms = str(BASE_XFORMS)
        self.exceptions = []


class ResetAttributesDialog(MayaDockableDialog):
    """Reset Attributes UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Dialog'

    def __init__(self, model, parent=None):
        """Constructor."""
        super(ResetAttributesDialog, self).__init__(parent=parent)

        self.model = model

        self.setLayout(QtWidgets.QGridLayout())
        self.layout().setContentsMargins(10, 10, 10, 10)

        # self.check_boxes = []
        check_boxes_layout = QtWidgets.QVBoxLayout()

        self.t_checkbox = QtWidgets.QCheckBox('Translates')
        check_boxes_layout.addWidget(self.t_checkbox)

        self.r_checkbox = QtWidgets.QCheckBox('Rotates')
        check_boxes_layout.addWidget(self.r_checkbox)

        self.s_checkbox = QtWidgets.QCheckBox('Scales')
        check_boxes_layout.addWidget(self.s_checkbox)

        self.user_defined_checkbox = QtWidgets.QCheckBox('User defined')
        check_boxes_layout.addWidget(self.user_defined_checkbox)

        # for channel in BASE_XFORMS:
        #     check_box = QtWidgets.QCheckBox(channel)
        #     check_boxes_layout.addWidget(check_box)
        #     self.check_boxes.append(check_box)
        # self.t_checkbox, self.r_check_box, self.s_checkbox = self.check_boxes
        # # check_boxes_layout.addStretch(10)

        self.layout().addLayout(check_boxes_layout, 0, 0)

        self.layout().addWidget(
            sw.SmartButton(
                callback=self._reset_attributes,
                icon=sw.SmartIcon('reset_attributes'), label=-1), 1, 0)

        self._init_ui()

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def reset_translates(self):
        if self.t_checkbox.isChecked():
            return None
        else:
            return [
                channel + axis
                for axis in AXES
                for channel in ['t', 'Translate']]

    @property
    def reset_rotates(self):
        if self.r_checkbox.isChecked():
            return None
        else:
            return [
                channel + axis
                for axis in AXES
                for channel in ['r', 'Rotate']]

    @property
    def reset_scales(self):
        if self.s_checkbox.isChecked():
            return None
        else:
            return [
                channel + axis
                for axis in AXES
                for channel in ['s', 'Scale']]

    @property
    def reset_custom_attributes(self):
        if self.user_defined_checkbox.isChecked():
            return None
        else:
            True

    @property
    def _ignored_channels(self):
        # xforms = self.model.ignored_xforms
        # axes = 'xyz'

        # xforms_short = [xform + axis for axis in axes for xform in xforms]
        # xforms_long = [
        #     XFORMS_DICT.get(xform) + axis.capitalize()
        #     for axis in axes for xform in xforms]
        # ['t', 'r', 's', 'Translate', 'Rotate', 'Scale', 'Custom_Attributes']
        # return xforms_short + xforms_long
        ignored_channels = []
        for _ in (
                self.reset_translates, self.reset_rotates, self.reset_scales,
                self.reset_custom_attributes):
            if _:
                ignored_channels.extend(_)
        LOGGER.info('ignored_channels: {}'.format(ignored_channels))
        return ignored_channels

    def _init_ui(self):
        # LOGGER.debug(
        #     'self.model.ignored_xforms: {}'.format(self.model.ignored_xforms))
        # for check_box, xform_short in zip(self.check_boxes, BASE_XFORMS):
        #     state = (1 - int(xform_short in self.model.ignored_xforms))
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
    @decorators.notify_user
    def _store_reset_data(self):
        """Store reset data values."""
        LOGGER.debug('self.selected_transforms: {}'.format(
            self.selected_transforms))
        reset_attributes.store_items_reset_attr_data(self.selected_transforms)

    # def _update_ignored_xforms(self):
    #     self.model.ignored_xforms = ''
    #     for xform_short, check_box in zip(BASE_XFORMS, self.check_boxes):
    #         self.model.ignored_xforms += (
    #             xform_short * (1 - int(check_box.isChecked()))
    #         )
    #     LOGGER.debug('self.model.ignored_xforms are now: {}'.format(
    #         self.model.ignored_xforms))

    # def _get_exceptions(self):
    #     return self.model.exceptions + self.ignored_channels()

    def _reset_attributes(self):
        reset_attributes.reset_items_attrs(
            self.selected_transforms, self._ignored_channels)

    @decorators.notify_user
    def _query_reset_data(self):
        """Query reset data stored on selected items."""
        for item in self.selected_transforms:
            LOGGER.debug('item: {}'.format(item))
            reset_attrs_data = self._get_reset_attr_data(item)
            LOGGER.info('reset_attrs_data: {}'.format(reset_attrs_data))
            message = ''
            if reset_attrs_data:
                for key, value in sorted(reset_attrs_data.items()):
                    line = '{}{}: {}'.format(SPACE, key, value)
                    message += '\n{}'.format(line)
                    LOGGER.info(line)
            info_dialog = smart_dialogs.InfoDialog(message)
            info_dialog.exec_()

    # QCheckBox stateChanged callbacks
    # @decorators.notify_user
    def _get_reset_attr_data(self, item):
        reset_attr_data = reset_attributes.get_stored_reset_attr_data(item)
        LOGGER.info('{}: {}'.format(item, reset_attr_data))
        return reset_attr_data


class ResetAttributesRigDialog(ResetAttributesDialog):
    """Reset Attributes UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Rig_Dialog'

    def __init__(self, model, parent=None):
        """Constructor."""
        super(ResetAttributesRigDialog, self).__init__(
            model=model, parent=parent)

        buttons_layout = QtWidgets.QVBoxLayout()

        buttons_layout.addWidget(sw.SmartButton(
            callback=self._query_reset_data,
            icon=sw.SmartIcon('query'), label=False))

        buttons_layout.addWidget(sw.SmartButton(
            callback=self._store_reset_data,
            icon=sw.SmartIcon('store'), label=False))

        self.layout().addLayout(buttons_layout, 0, 1)
