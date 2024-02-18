from qtpy.QtWidgets import QAction

from ._base_context_menu import BaseContextMenu


class AssetEditMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set_controller(self, controller):
        super().set_controller(controller)
        action_settings = self.controller.get_asset_edit_action_settings()
        self._add_actions(action_settings)


class AssetAnimateMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set_controller(self, controller):
        super().set_controller(controller)
        assert self.controller, f'Expected a self.controller, got: ' \
                                f'{self.controller}.'

        title = controller.asset.name

        title_action = QAction(title.capitalize(), self)
        title_action.setEnabled(False)  # To make it non-selectable
        font = title_action.font()
        font.setBold(True)
        font.setPointSize(14)
        title_action.setFont(font)
        self.addAction(title_action)
        self.addSection('')

        action_settings = self.controller.get_asset_animate_action_settings()
        self._add_actions(action_settings)
