from smks_core.src.maya.rigging.switch_kinematics import get_limb
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class Ribbon(AMTool):
    """
    <p>
    <h3>Ribbon</h3>
    <br>
    <b><i>
    Create a ribbon using python script (Not fully implemented yet)
    </i></b>
    </p>
    """
    def __init__(self, toolbox):
        super().__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'ribbon'

    def color(self):
        return self.get_color('gray')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)

        from smks_core.src.pymonk.maya.builders.rig_builders.ribbon_rig_builder import RibbonRigBuilder
        from smks_core.src.exceptions import SelectionError
        from smks_core.src.pymonk.controllers.pymonk_maya_controller import \
            PymonkMayaController

        pymonk_controller = PymonkMayaController()
        selected_limb_models = pymonk_controller.selected_limb_models
        if len(selected_limb_models) > 1:
            raise SelectionError(f'Expected only 1 PymelLimb, got '
                                 f'{len(selected_limb_models)}')
        pymel_limb = selected_limb_models[0]
        # limb_settings = pymonk_controller.get_limb_settings_from_pymel_limb(
        #     pymel_limb)
        limb = get_limb()
        builder = RibbonRigBuilder(limb)
        builder.build()


Ribbon(get_toolbox_for(__file__))
