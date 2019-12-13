"""Generate From Ffd Ui."""
import logging
from qtpy import QtWidgets
from supa.tools.lib.py_tools.maya import display, deformers, selection
from supa.tools.lib.py_tools.rigging import rig_ffd, rig_tools
from supa.tools.lib.py_tools.qt import combo_boxes, smart_widgets as sw


SPACE = ' ' * 4


class GenerateItemsFromFfdUiModel(object):
    """Generate From Ffd Model Class."""

    def __init__(self):
        """Generate From Ffd Model."""
        super(GenerateItemsFromFfdUiModel, self).__init__()
        self.add_nulls = True
        self.auto_skin = True
        self.auto_rig = True


class GenerateItemsFromFfdUi(QtWidgets.QWidget):
    """Rig Ffd."""

    def __init__(self, model=None, parent=None):
        """Generate From Ffd Main Class."""
        super(GenerateItemsFromFfdUi, self).__init__(parent=parent)
        self.model = model

        axis_tooltip = (
            'Local Axis of the Lattice transform that points from the wanted '
            'Left Side, to the wanted Right Side.')

        layout = QtWidgets.QVBoxLayout()

        label_layout = QtWidgets.QHBoxLayout()

        label = QtWidgets.QLabel('Lattice Local Right -> Left Axis')
        label.setMaximumWidth(180)
        label.setToolTip(axis_tooltip)

        self.axis_combo_box = combo_boxes.AxisComboBox()
        self.axis_combo_box.setToolTip(axis_tooltip)

        label_layout.addWidget(label)
        label_layout.addWidget(self.axis_combo_box)

        options_layout = QtWidgets.QHBoxLayout()

        check_boxes = (
            ('Add Nulls', self._add_nulls_state_changed, self.model.add_nulls),
            ('Auto Skin', self._auto_skin_state_changed, self.model.auto_skin),
            ('Auto Rig', self._auto_rig_state_changed, self.model.auto_rig)
        )
        for label, callback, model_var in check_boxes:
            cb_layout = QtWidgets.QHBoxLayout()
            check_box = QtWidgets.QCheckBox()
            check_box.setChecked(model_var)
            check_box.stateChanged.connect(callback)
            q_label = QtWidgets.QLabel(label)
            cb_layout.addWidget(check_box)
            cb_layout.addWidget(q_label)
            cb_layout.addStretch()

            options_layout.addLayout(cb_layout)

        layout.addLayout(label_layout)
        layout.addLayout(options_layout)

        # Run Button ##########################################################
        # button = QtWidgets.QPushButton('Generate Items From Ffd !')

        for callback in (self._generate_items_from_ffd, self._mirror_ffd):
            layout.addWidget(
                sw.SmartButton(callback, icon=sw.SmartIcon('ffd')))
        # button.setMinimumWidth(200)
        # button.clicked.connect(self.button_pushed)
        # button.setStyleSheet("QPushButton {background-color: green;}")
        # ######################################################################

        layout.addStretch()

        self.setLayout(layout)

    def _add_nulls_state_changed(self, state):
        logger = logging.getLogger('_add_nulls_state_changed')
        logger.setLevel(logging.DEBUG)
        self.model.add_nulls = state
        logger.debug('self.model.add_nulls: {}'.format(self.model.add_nulls))

    def _auto_skin_state_changed(self, state):
        logger = logging.getLogger('_auto_skin_state_changed')
        logger.setLevel(logging.DEBUG)
        self.model.auto_skin = state
        logger.debug('self.model.auto_skin: {}'.format(self.model.auto_skin))

    def _auto_rig_state_changed(self, state):
        logger = logging.getLogger('_auto_rig_state_changed')
        logger.setLevel(logging.DEBUG)
        self.model.auto_rig = state
        logger.debug('self.model.auto_rig: {}'.format(self.model.auto_rig))

    def get_selected_ffd(self):
        selected_ffd = selection.get_selected_items_of_type('lattice')
        if selected_ffd:
            return selected_ffd[-1]
        else:
            return ''

    def _generate_items_from_ffd(self):
        """Generate Items From Ffd."""
        logger = logging.getLogger('button_pushed')
        logger.setLevel(logging.DEBUG)

        selected_ffd = self.get_selected_ffd()
        if selected_ffd:
            joints = rig_ffd.rig_ffd(
                selected_ffd,
                axis=self.axis_combo_box.get_axis_vec(),
                shape_aspect=self.model.shape_preset,
                add_nulls=self.model.add_nulls,
                auto_skin=self.model.auto_skin,
                auto_rig=self.model.auto_rig)

            if not joints:
                logger.warning('No joint created during rig_ffd!')
                return False

            logger.debug('joints:')
            for joint in joints:
                logger.debug('{}- {}'.format(SPACE, joint))

            if self.model.auto_rig:
                logger.debug(
                    "{}Auto_rigging {} joints...".format(SPACE, len(joints)))
                controllers, followers_dict = rig_tools.rig_items(
                    joints,
                    shape_preset=self.model.shape_preset,
                    add_nulls=self.model.add_nulls,
                    base_name=self.model.base_name,
                    direction=self.model.shape_direction,
                    scale=(1, 1, 1),
                    rig_mode=self.model.rig_mode)
                logger.debug('controllers:')
                for controller in controllers:
                    logger.debug('{}- {}'.format(SPACE, controller))
                if controllers:
                    if self.model.auto_color:
                        logger.info('Applying auto_color ...')
                        display.set_auto_color(controllers)
                    return True

    def _mirror_ffd(self):
        lattices = selection.get_selected_items_of_type('lattice')
        if lattices:
            if not len(lattices) > 1:
                logging.error("Please select at least 2 lattices")
                return False

            source_lattice = lattices[0]
            for dest_lattice in lattices[1:]:
                deformers.MirrorFfd(
                    source_lattice, dest_lattice,
                    mirror_axis=self.axis_combo_box.get_axis_vec())
