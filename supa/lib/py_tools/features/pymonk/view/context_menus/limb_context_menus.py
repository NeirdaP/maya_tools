from qtpy.QtGui import QFont
from qtpy.QtWidgets import QAction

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
        super(LimbEditMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(LimbEditMenu, self).set_controller(controller)
        assert self.model, 'Please set a model using set_model() method first.'

        # hovered_limb_models = self.model.get_hovered_limb_models()
        # LOGGER.debug(f'hovered_limb_models: {hovered_limb_models}')
        # self.model.set_target_limb_models(hovered_limb_models)

        self.model.set_hovered_as_target()

        action_settings = (
            (self.controller.add_child_limb_on_hovered, 'add'),
            (self.controller.parent_selected_limbs, 'parent'),
            (self.controller.set_follower_limbs, 'follower'),
            # (self.controller.mirror_limb, 'mirror_limb'),
            (self.controller.delete_hovered_limb, 'delete'),
            ('Guides', 'asset_guides'),
            (self.controller.create_or_rebuild_guides_on_hovered,
             'add'),
            (self.controller.mirror_limb_guides, 'mirror_limb_guides'),
            (self.controller.mirror_limb_guides_with_custom_shapes,
             'mirror_limb_guides_with_custom_shapes'),
            (self.controller.delete_target_limbs_guides, 'delete'),
            ('Mod', 'eye'),
            (self.controller.create_limb_mod, 'eye'),
            ('Rig', 'rig'),
            (self.controller.build_limb_rig, 'add'),
            (self.controller.delete_hovered_limb_rig, 'delete'),
        )
        self._add_actions(action_settings)


class LimbAnimateMenu(_AbstractLimbMenu):
    def __init__(self, *args, **kwargs):
        super(LimbAnimateMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(LimbAnimateMenu, self).set_controller(controller)
        assert self.controller, f'Expected a self.controller, got: ' \
                                f'{self.controller}.'
        assert self.model, 'Please set a model using set_model() method first.'

        self.model.set_hovered_as_target()

        # Menu title ----------------------------------------------------------
        title = controller.limb.label

        title_action = QAction(title.capitalize(), self)
        title_action.setEnabled(False)  # To make it non-selectable
        font = title_action.font()
        font.setBold(True)
        font.setPointSize(14)
        title_action.setFont(font)
        self.addAction(title_action)
        self.addSection('')
        # ---------------------------------------------------------------------

        # Menu content
        action_settings = ((controller.select_all, 'select'),
                           (controller.ik, 'ik'),
                           (controller.fk, 'fk'),
                           (controller.reset, 'reset'))
        self._add_actions(action_settings)
        # ---------------------------------------------------------------------
