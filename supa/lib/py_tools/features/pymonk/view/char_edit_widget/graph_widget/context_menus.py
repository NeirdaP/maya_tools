from qtpy import QtWidgets
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.logging import LOGGER
import maya.cmds as cmds
import traceback


class ContextMenu(QtWidgets.QMenu):
    def __init__(self, controller, *args, **kwargs):
        super(ContextMenu, self).__init__(*args, **kwargs)
        self.controller = controller


class CharacterContextMenu(ContextMenu):
    def __init__(self, *args, **kwargs):
        super(CharacterContextMenu, self).__init__(*args, **kwargs)

        settings = (
            (self.controller.rename_character, 'set_value'),
            (self.controller.apply_preset, 'add'),
            (self.controller.create_guides, 'add'),
            (self.controller.build_rig, 'rig'),
            (self.controller.unbuild_rig, 'remove'),
        )
        for callback, icon_name in settings:
            icon = sw.SmartIcon(icon_name)
            self.addAction(icon, utils.get_nice_name(callback), callback)


class LimbContextMenu(ContextMenu):
    def __init__(self, hovered_limbs=[], *args, **kwargs):
        super(LimbContextMenu, self).__init__(*args, **kwargs)
        self._hovered_limbs = hovered_limbs
        settings = (
            (self._add_child_limb, 'add'),
            (self._create_limb_guide, 'add'),
            (self._rebuild_limb_guide, 'rig'),
            (self._build_limb, 'rig'),
<<<<<<< HEAD
            (self._delete_guide, 'remove'),
            (self._unbuild_limb, 'remove'),
=======
            (self._mirror_limb, 'rig'),
            (self._unbuild_limb, 'remove'),
            (self._rebuild_limb, 'remove'),
>>>>>>> dba29aa33cec35a1e74ba913a62f20c8ac52e49e
        )
        for callback, icon_name in settings:
            icon = sw.SmartIcon(icon_name)
            self.addAction(icon, utils.get_nice_name(callback), callback)

    @property
    def hovered_limbs(self):
        LOGGER.info('self._hovered_limbs: {}'.format(self._hovered_limbs))
        return self._hovered_limbs

    @property
    def hovered_limb(self):
        if len(self.hovered_limbs) > 1:
            raise RuntimeError('Expected only one hovered_limb, '
                               'got {}.'.format(len(self.hovered_limbs)))
        return self.hovered_limbs[0]

    def _add_child_limb(self):
        try:
            self.controller.add_child_limb(self.hovered_limb)
        except Exception as e:
            traceback.print_exc()
            raise e
            # raise RuntimeError(
            #     'A child limb can only be added to one limb at a time. '
            #     'Expected one limb, got: {}'.format(self.hovered_limbs))

    def _create_limb_guide(self):
        if len(self.hovered_limbs) > 1:
            raise RuntimeError(
                'A child limb can only be added to one limb at a time. '
                'Expected one limb, got: {}'.format(self.hovered_limbs))
        limb_loc = self.hovered_limbs[0]
        LOGGER.info('self.hovered_limbs: {}'.format(self.hovered_limbs))
        self.controller.create_limb_guide(limb_loc)

    def _rebuild_limb_guide(self):
        limb_loc = self.hovered_limbs[0]
        if cmds.objExists (limb_loc + '*_guide') :
            self.controller.rebuild_limb_guide(limb_loc)
        else :
            raise RuntimeError ('Guide doesnt exist yet')

    def _build_limb(self):
        LOGGER.info('self.hovered_limbs: {}'.format(self.hovered_limbs))
        LOGGER.info('self.hovered_limb: {}'.format(self.hovered_limb))
        self.controller.build_limb(self.hovered_limb)

    def _unbuild_limb(self):
        LOGGER.info('self.hovered_limbs: {}'.format(self.hovered_limbs))
<<<<<<< HEAD
        self.controller.unbuild_limb()

    def _delete_guide (self):
        limb_loc = self.hovered_limbs[0]
        if cmds.objExists (limb_loc + '*_guide') :
            self.controller.delete_guide(limb_loc)
        else :
            raise RuntimeError ('Guide doesnt exist yet')


=======
        self.controller.unbuild_limb(self.hovered_limb)

    def _rebuild_limb(self):
        LOGGER.info('self.hovered_limbs: {}'.format(self.hovered_limbs))
        LOGGER.info('self.hovered_limb: {}'.format(self.hovered_limb))
        self.controller.rebuild_limb(self.hovered_limb)

    def _mirror_limb(self):
        LOGGER.info('self.hovered_limbs: {}'.format(self.hovered_limbs))
        LOGGER.info('self.hovered_limb: {}'.format(self.hovered_limb))
        self.controller.mirror_limb(self.hovered_limb)
>>>>>>> dba29aa33cec35a1e74ba913a62f20c8ac52e49e
