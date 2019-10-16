"""Rig Eye View."""
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import holders, smart_widgets as sw
from . import controller

# reload(holders)
# reload(sw)
# reload(controller)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class RigEyeUiModel(object):
    """Eye Model."""

    def __init__(self):
        """Constructor."""
        super(RigEyeUiModel, self).__init__()
        self.eye_center_item = ''
        self.eye_tip_item = ''
        self.offset_anim = ''
        self.lattice = ''
        self.aim_pos_off_null = ''
        self.anim_grp = ''


class RigEyeUi(QtWidgets.QWidget):
    """Rig Eye."""

    def __init__(self, model, parent=None):
        """Constructor."""
        super(RigEyeUi, self).__init__(parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()
        grid_layout = QtWidgets.QGridLayout()

        rig_layout = QtWidgets.QVBoxLayout()
        settings = (
            (
                'eye_center_item', self.model.eye_center_item,
                self._update_eye_center_item, 'eye_center'),
            (
                'eye_tip_item', self.model.eye_tip_item,
                self._update_eye_tip_item, 'eye_tip'),
            (
                'offset_anim', self.model.offset_anim,
                self._update_offset_anim, None),
            (
                'lattice', self.model.lattice,
                self._update_lattice, None),
            (
                'aim_pos_off_null', self.model.aim_pos_off_null,
                self._update_aim_pos_off_null, None),
            (
                'anim_grp', self.model.anim_grp,
                self._update_anim_grp, None))

        smart_holders = []
        for label, model_var, callback, icon in settings:
            item_type = 'transform'
            if icon:
                label = None
                item_type = icon
            holder = holders.SmartHolder(
                label=label,
                item_type=item_type,
                callback=callback,
                icon=icon)
            logging.info('holder: {}'.format(holder))
            smart_holders.append(holder)
        logging.info('smart_holders: {}'.format(smart_holders))
        self.eye_center_item_holder = smart_holders[0]
        self.eye_tip_item_holder = smart_holders[1]
        self.offset_anim_holder = smart_holders[2]
        self.lattice_holder = smart_holders[3]
        self.aim_pos_off_null_holder = smart_holders[4]
        self.anim_grp_holder = smart_holders[5]

        rig_eye_btn = sw.SmartButton(
            self._rig_eye, icon=sw.SmartIcon('eye'))
        patch_eye_btn = sw.SmartButton(
            self._patch_eye, icon=sw.SmartIcon('patch'))

        logging.info('{0}\nAdding first holders...'.format('-' * 80))
        h_layout = QtWidgets.QHBoxLayout()
        for holder in smart_holders[:2]:
            logging.info('{}- {}'.format(SPACE, holder))
            h_layout.addWidget(holder)
        rig_layout.addLayout(h_layout)
        rig_layout.addWidget(rig_eye_btn)

        patch_layout = QtWidgets.QVBoxLayout()
        patch_grid_layout = QtWidgets.QGridLayout()
        offset = 2
        row = 0
        col = 0
        for i, holder in enumerate(smart_holders[2:]):
            if holder != smart_holders[offset + i]:
                raise RuntimeError(
                    'unexpected holder index (i: {}, offset + i: {})'.format(
                        i, offset + 1))
            if not col:
                patch_grid_layout.addWidget(smart_holders[offset + i], row, col)
                col += 1
                patch_grid_layout.addWidget(smart_holders[offset + i + 1], row, col)
                row += 1
            elif col:
                col = 0
        patch_layout.addLayout(patch_grid_layout)
        patch_layout.addWidget(patch_eye_btn)

        grid_layout.addWidget(QtWidgets.QGroupBox('Rig'), 0, 0)
        grid_layout.addWidget(QtWidgets.QGroupBox('Patch'), 1, 0)
        grid_layout.addLayout(rig_layout, 0, 1)
        grid_layout.addLayout(patch_layout, 1, 1)

        layout.addLayout(grid_layout)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.eye_center_item_holder.set(self.model.eye_center_item)
        self.eye_tip_item_holder.set(self.model.eye_tip_item)
        self.offset_anim_holder.set(self.model.offset_anim)
        self.lattice_holder.set(self.model.lattice)
        self.aim_pos_off_null_holder.set(self.model.aim_pos_off_null)
        self.anim_grp_holder.set(self.model.anim_grp)

    def _update_eye_center_item(self):
        logging.info(
            'self.eye_center_item_holder: {}'.format(
                self.eye_center_item_holder))
        self.model.eye_center_item = self.eye_center_item_holder.get()

    def _update_eye_tip_item(self):
        self.model.eye_tip_item = self.eye_tip_item_holder.get()

    def _update_offset_anim(self):
        self.model.offset_anim = self.offset_anim_holder.get()

    def _update_lattice(self):
        self.model.lattice = self.lattice_holder.get()

    def _update_aim_pos_off_null(self):
        self.model.aim_pos_off_null = self.aim_pos_off_null_holder.get()

    def _update_anim_grp(self):
        self.model.anim_grp = self.anim_grp_holder.get()

    def _rig_eye(self):
        """
        Rig eye.

        from a center and a tip item (defining the eye's default radius
        and aiming orientation).
        """
        logging.info(
            'self.model.eye_center_item: {}'.format(self.model.eye_center_item))
        logging.info(
            'self.model.eye_tip_item: {}'.format(self.model.eye_tip_item))

        eye_controller = controller.EyeController(
            center_item=self.model.eye_center_item,
            tip_item=self.model.eye_tip_item)
        eye_controller.rig_eye()

    def _patch_eye(self):
        """Patch eye rig by adding a master null to place and scale it."""
        print self.model.__dict__
        logging.info(
            'self.model.offset_anim: {}'.format(self.model.offset_anim))
        logging.info(
            'self.model.lattice: {}'.format(self.model.lattice))
        logging.info(
            'self.model.aim_pos_off_nulll: {}'.format(
                self.model.aim_pos_off_nulll))
        logging.info(
            'self.model.anim_grp: {}'.format(self.model.anim_grp))

        self.controller.patch_eye(
            offset_anim=self.model.offset_anim,
            lattice=self.model.lattice,
            aim_pos_off_nulll=self.model.aim_pos_off_nulll,
            anim_grp=self.model.anim_grp)
