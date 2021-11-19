"""Rig Eye View."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from supa.lib.py_tools.qt import holders, smart_widgets as sw
from supa.lib.py_tools.mel_automonk import patch
# from . import eye_controller as e_ctrl
from smks_core.rigging.eye import controller as e_ctrl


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

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(RigEyeUi, self).__init__(*args, **kwargs)
        self.controller = controller
        self.model = self.controller.model

        layout = QtWidgets.QVBoxLayout()
        grid_layout = QtWidgets.QGridLayout()

        rig_layout = QtWidgets.QVBoxLayout()
        settings = (
            ('eye_center_item', self._update_eye_center_item, 'eye_center'),
            ('eye_tip_item', self._update_eye_tip_item, 'eye_tip'),
            ('offset_anim', self._update_offset_anim, None),
            ('lattice', self._update_lattice, None),
            ('aim_pos_off_null', self._update_aim_pos_off_null, None),
            ('anim_grp', self._update_anim_grp, None),
        )

        smart_holders = []
        for label, callback, icon in settings:
            holder = holders.SmartHolder(
                label=None if icon else label,
                item_type=icon if icon else 'transform',
                callback=callback,
                icon=icon)
            LOGGER.debug('holder: {}'.format(holder))
            smart_holders.append(holder)
        LOGGER.debug('smart_holders: {}'.format(smart_holders))
        self.eye_center_item_holder = smart_holders[0]
        self.eye_tip_item_holder = smart_holders[1]
        self.offset_anim_holder = smart_holders[2]
        self.lattice_holder = smart_holders[3]
        self.aim_pos_off_null_holder = smart_holders[4]
        self.anim_grp_holder = smart_holders[5]

        rig_eye_btn = sw.SmartButton(self._rig_eye, icon=sw.SmartIcon('eye'))
        patch_eye_btn = sw.SmartButton(self._patch_eye, icon=sw.SmartIcon(
            'patch'))

        LOGGER.debug('{0}\nAdding first holders...'.format('-' * 80))
        h_layout = QtWidgets.QHBoxLayout()
        for holder in smart_holders[:2]:
            LOGGER.debug('{}- {}'.format(SPACE, holder))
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
                patch_grid_layout.addWidget(
                    smart_holders[offset + i], row, col)
                col += 1
                patch_grid_layout.addWidget(
                    smart_holders[offset + i + 1], row, col)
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

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def eye_center_item(self):
        return self.eye_center_item_holder.get()
        # return self.model.eye_center_item

    @eye_center_item.setter
    def eye_center_item(self, value):
        self.model.eye_center_item = value

    @property
    def eye_tip_item(self):
        return self.eye_tip_item_holder.get()

    @eye_tip_item.setter
    def eye_tip_item(self, value):
        self.model.eye_tip_item = value

    @property
    def offset_anim(self):
        return self.offset_anim_holder.get()

    @offset_anim.setter
    def offset_anim(self, value):
        self.model.offset_anim = value

    @property
    def lattice(self):
        return self.lattice_holder.get()

    @lattice.setter
    def lattice(self, value):
        self.model.lattice = value

    @property
    def aim_pos_off_null(self):
        return self.aim_pos_off_null_holder.get()

    @aim_pos_off_null.setter
    def aim_pos_off_null(self, value):
        self.model.aim_pos_off_null = value

    @property
    def anim_grp(self):
        return self.anim_grp_holder.get()

    @anim_grp.setter
    def anim_grp(self, value):
        self.model.anim_grp = value

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    #
    def _initialize(self):
        self.eye_center_item_holder.set(self.eye_center_item)
        self.eye_tip_item_holder.set(self.model.eye_tip_item)
        self.offset_anim_holder.set(self.model.offset_anim)
        self.lattice_holder.set(self.model.lattice)
        self.aim_pos_off_null_holder.set(self.model.aim_pos_off_null)
        self.anim_grp_holder.set(self.model.anim_grp)

    def _update_eye_center_item(self):
        LOGGER.debug('self.eye_center_item_holder: {}'.format(
            self.eye_center_item_holder))
        self.eye_center_item = self.eye_center_item_holder.get()

    def _update_eye_tip_item(self):
        self.eye_tip_item = self.eye_tip_item_holder.get()

    def _update_offset_anim(self):
        self.offset_anim = self.offset_anim_holder.get()

    def _update_lattice(self):
        self.lattice = self.lattice_holder.get()

    def _update_aim_pos_off_null(self):
        self.aim_pos_off_null = self.aim_pos_off_null_holder.get()

    def _update_anim_grp(self):
        self.anim_grp = self.anim_grp_holder.get()

    def _rig_eye(self):
        """
        Rig eye.

        from a center and a tip item (defining the eye's default radius
        and aiming orientation).
        """
        LOGGER.debug('self.eye_center_item: {}'.format(self.eye_center_item))
        LOGGER.debug('self.eye_tip_item: {}'.format(self.eye_tip_item))

        eye_controller = e_ctrl.EyeController(
            center_item=self.eye_center_item,
            tip_item=self.eye_tip_item)
        eye_controller.rig_eye()

    def _patch_eye(self):
        """Patch eye rig by adding a master null to place and scale it."""
        LOGGER.debug('self.offset_anim: {}'.format(self.offset_anim))
        LOGGER.debug('self.lattice: {}'.format(self.lattice))
        LOGGER.debug('self.aim_pos_off_nulll: {}'.format(
            self.aim_pos_off_nulll))
        LOGGER.debug('self.anim_grp: {}'.format(self.anim_grp))

        patch.patch_eye(
            offset_anim=self.offset_anim,
            lattice=self.lattice,
            aim_pos_off_nulll=self.aim_pos_off_nulll,
            anim_grp=self.anim_grp)
