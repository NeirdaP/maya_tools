from qtpy.QtWidgets import QAction

from smks_core.logging import LOGGER
from ._base_context_menu import BaseContextMenu


class _AbstractLimbMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super(_AbstractLimbMenu, self).__init__(*args, **kwargs)
        self._model = None

    @property
    def model(self):
        return self._model

    def set_model(self, model):
        self._model = model


class LimbEditMenu(_AbstractLimbMenu):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set_controller(self, controller):
        super().set_controller(controller)
        assert self.model, 'Please set a model using set_model() method first.'

        # hovered_limb_models = self.model.get_hovered_limb_models()
        # LOGGER.debug(f'hovered_limb_models: {hovered_limb_models}')
        # self.model.set_target_limb_models(hovered_limb_models)

        controller.set_hovered_as_target()

        action_settings = (
            (controller.add_child_limb_on_hovered, 'add'),
            (controller.parent_selected_limbs, 'parent'),
            (controller.set_follower_limbs, 'follower'),
            (controller.add_limb_geometries_on_hovered, 'geometries'),
            (controller.remove_limb_geometries_from_hovered, 'geometries'),
            # (self.controller.mirror_limb, 'mirror_limb'),
            (controller.delete_hovered_limbs, 'delete'),
            ('Guides', 'asset_guides'),
            (controller.create_or_rebuild_guides_on_hovered, 'add'),
            (controller.mirror_limb_guides, 'mirror_limb_guides'),
            (controller.mirror_limb_guides_with_custom_shapes,
             'mirror_limb_guides_with_custom_shapes'),
            (controller.delete_target_limbs_guides, 'delete'),
            ('Mod', 'eye'),
            (controller.create_limb_mod, 'eye'),
            ('Rig', 'rig'),
            (controller.build_limb_rig, 'add'),
            (controller.connect_selected_anims_as_fk, 'fk'),
            (controller.connect_selected_anims_as_ik, 'ik'),
            (controller.connect_selected_anims_as_leader, 'leader'),
            (controller.connect_selected_anims_as_follower, 'follower'),
            (controller.reset_connected_fk_anims, 'fk'),
            (controller.reset_connected_ik_anims, 'fk'),
            (controller.reset_connected_leader_anims, 'leader'),
            (controller.reset_connected_follower_anims, 'follower'),
            (controller.delete_hovered_limbs_rig, 'delete'),
        )
        self._add_actions(action_settings)


class LimbAnimateMenu(_AbstractLimbMenu):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set_controller(self, controller):
        super().set_controller(controller)
        assert self.controller, f'Expected a self.controller, got: ' \
                                f'{self.controller}.'
        assert self.model, 'Please set a model using set_model() method first.'

        assert controller.limb, f'Expected a limb from controller, got: ' \
                                f'{controller.limb}.'

        controller.set_hovered_as_target()

        # Menu title ----------------------------------------------------------
        title = controller.limb.label
        add_ik = controller.limb.add_ik
        ik = controller.limb.ik
        fk = controller.limb.fk
        LOGGER.info(f'limb: {controller.limb}')
        LOGGER.info(f'ik: {ik}')
        LOGGER.info(f'fk: {fk}')

        title_action = QAction(title.capitalize(), self)
        # title_action.setEnabled(False)  # To make it non-selectable
        title_action.triggered.connect(controller.select_limb)
        font = title_action.font()
        font.setBold(True)
        font.setPointSize(14)
        title_action.setFont(font)
        self.addAction(title_action)
        self.addSection('')
        # ---------------------------------------------------------------------

        # Menu content
        action_settings = [(controller.select_all, 'select'), ]
        if add_ik:
            if ik:
                action_settings.append((controller.fk, 'fk'))
            if fk:
                action_settings.append((controller.ik, 'ik'))
        action_settings.append((controller.reset, 'reset'))
        self._add_actions(action_settings)
        # ---------------------------------------------------------------------
