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
        super(Ribbon, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'ribbon'

    def color(self):
        return self.get_color('gray')

    def run(self, session, environment, context_oid):
        super(Ribbon, self).run(session, environment, context_oid)
        from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
            pymonk_maya_controller import PymonkMayaController
        from smks_core.rigging.pymonk.builders.rig_builders.ribbon_rig_builder \
            import RibbonRigBuilder
        from smks_core.utils.maya.exceptions import SelectionError

        pymonk_controller = PymonkMayaController()
        selected_pymel_limbs = pymonk_controller.selected_pymel_limbs
        if len(selected_pymel_limbs) > 1:
            raise SelectionError(f'Expected only 1 PymelLimb, got '
                                 f'{len(selected_pymel_limbs)}')
        pymel_limb = selected_pymel_limbs[0]
        limb_settings = pymonk_controller.get_limb_settings_from_pymel_limb(
            pymel_limb)
        builder = RibbonRigBuilder(pymel_limb=pymel_limb,
                                   limb_settings=limb_settings)
        builder.build()


Ribbon(get_toolbox_for(__file__))
