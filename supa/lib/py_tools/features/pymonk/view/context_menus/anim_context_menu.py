from qtpy.QtWidgets import QAction

from smks_core.rigging.constraint_switches import get_control_attrs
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

        control_attrs_dict = controller.get_control_attrs()
        callbacks = {'point': controller.point_switch, 'orient': controller.orient_switch,
                     'parent': controller.parent_switch}

        for constraint_type, control_attr in control_attrs_dict.items():
            action_settings.append((callbacks.get(constraint_type), f'{constraint_type}_switch'))

        self._add_actions(action_settings)
        # ---------------------------------------------------------------------
