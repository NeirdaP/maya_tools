import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import holders, smart_widgets as sw
from supa.tools.lib.py_tools.rigging import eye

reload(holders)
reload(sw)
reload(eye)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class RigEyeModel(object):
    """Eye Model."""

    def __init__(self):
        """Constructor."""
        super(VisibilitySwitchModel, self).__init__()
        self.offset_anim = ''
        self.lattice = ''
        self.aim_pos_off_null = ''
        self.anim_grp = ''


class RigEyeUi(QtWidgets.QWidget):
    """Visibility Switch."""

    def __init__(self, model, parent=None):
        """Constructor."""
        super(VisibilitySwitchUi, self).__init__(parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        (offset_anim, self.model.offset_anim),
        (lattice, self.model.lattice),
        (aim_pos_off_null, self.model.aim_pos_off_null),
        (anim_grp, self.model.anim_grp),


        self.switch_holder_holder = holders.SmartHolder(
            label= 'switch_holder',
            item_type='transform',
            callback=self._update_switch_holder)

        grid_layout = QtWidgets.QGridLayout()
        settings = (
            (
                'Switch Name',
                'Switch Attribute Name',
                self._update_switch_name,
                self.model.switch_name
            ),
            (
                'Switch Labels',
                'Enum labels (Optionnal)',
                self._update_switch_labels,
                self.model.switch_labels
            )
        )

        for i, (label, tooltip, callback, model_var) in enumerate(settings):
            label = QtWidgets.QLabel(label)
            label.setToolTip(tooltip)
            line = QtWidgets.QLineEdit()
            line.setText(str(model_var))
            line.textChanged.connect(callback)
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(line, i, 1)

        button = sw.SmartButton(self._create_visibility_switch)

        layout.addWidget(self.switch_holder_holder)
        layout.addLayout(grid_layout)
        layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.input_items_holder.set_multi(self.model.input_items)
        self.switch_holder_holder.set(self.model.switch_holder)

    def _update_switch_name(self, text):
        self.model.switch_name = text
        logging.info(
            'self.model.switch_name: {}'.format(self.model.switch_name))


    def _update_switch_labels(self, text):
        """Enter as many labels as input items selected. Separate with."""
        self.model.switch_labels = text

        logging.info(
            'self.model.switch_labels: {}'.format(self.model.switch_labels))

    def _update_switch_holder(self):
        self.model.switch_holder = self.switch_holder_holder.get()

    def _rig_eye(self):
        """Rig eye."""
        logging.info(
            'self.model.offset_anim: {}'.format(self.model.offset_anim))
        logging.info(
            'self.model.lattice: {}'.format(self.model.lattice))
        logging.info(
            'self.model.aim_pos_off_nulll: {}'.format(
                self.model.aim_pos_off_nulll))
        logging.info(
            'self.model.anim_grp: {}'.format(self.model.anim_grp))


        eye.patch_eye(
            offset_anim='joint1__offset_anim',
            lattice='joint1__ffdLattice',
            aim_pos_off_nulll='joint1__aim_position_offset_null',
            anim_grp='joint1__anim_grp')
