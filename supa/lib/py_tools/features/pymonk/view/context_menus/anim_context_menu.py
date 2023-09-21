from qtpy.QtWidgets import QAction

from smks_core.utils.python.decorators import measure_elapsed_time
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menus \
    import _AbstractLimbMenu


class AnimAnimateMenu(_AbstractLimbMenu):
    def __init__(self, *args, **kwargs):
        super(AnimAnimateMenu, self).__init__(*args, **kwargs)

    @measure_elapsed_time
    def set_controller(self, controller):
        super(AnimAnimateMenu, self).set_controller(controller)
        assert self.controller, f'Expected a self.controller, got: ' \
                                f'{self.controller}.'
        assert self.model, 'Please set a model using set_model() method first.'

        self.controller.set_hovered_as_target()

        # Menu title ----------------------------------------------------------
        title = controller.anim.nodeName()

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
        action_settings = ((controller.show, 'show'),
                           (controller.hide, 'hide'),
                           (controller.reset, 'reset'))

        action_settings = list(action_settings)

        action_settings.append((controller.point_switch, 'point_switch'))
        action_settings.append((controller.orient_switch, 'orient_switch'))
        action_settings.append((controller.parent_switch, 'parent_switch'))

        self._add_actions(action_settings)
        # ---------------------------------------------------------------------
