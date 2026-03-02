from maya_tools.src.tools.abstract.am_tool import AMTool


class RibbonTool(AMTool):
    """
    <p>
    <h3>Ribbon</h3>
    <br>
    <b><i>
    Create a ribbon using python script (Not fully implemented yet)
    </i></b>
    </p>
    """
    _icon_name = 'ribbon'

    def color(self):
        return self.ToolColor.GREY

    def run(self):
        super().run()

        from smks_core.src.exceptions import SelectionError
        from smks_core.src.maya.rigging.switch_kinematics import get_limb

        # Pymonk
        from pymonk.src.maya.pymonk_maya_facade import PymonkMayaFacade
        from pymonk.src.maya.build.rig_orchestrators.ribbon import (
            RibbonRigOrchestrator)

        pymonk_controller = PymonkMayaFacade()
        selected_limb_models = pymonk_controller.selected_limb_models
        if len(selected_limb_models) > 1:
            raise SelectionError(f'Expected only 1 PymelLimb, got '
                                 f'{len(selected_limb_models)}')
        pymel_limb = selected_limb_models[0]
        # limb_settings = pymonk_controller.get_limb_settings_from_pymel_limb(
        #     pymel_limb)
        limb = get_limb()
        builder = RibbonRigOrchestrator(limb)
        builder.execute()
