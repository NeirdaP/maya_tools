"""Pymonk Panel Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class PymonkLimbsFix(AMTool):
    """
    <p>
    <h3>Pymonk Panel</h3>
    <br>
    <b><i>
    Fix Old Pymonk Limbs wich lack build_type attribute.
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super().__init__(toolbox)
        self._model = None
        self._view = None
        self._controller = None

    def title(self):
        """Tool Title."""
        return 'Pymonk'

    def icon(self):
        """Tool Icon."""
        return "patch"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from maya import cmds
        from smks_core.logging import LOGGER
        from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools\
            import _update_all_limb_models_with_build_type_attribute

        auto_update = not cmds.ls('*.build_type')
        if auto_update:
            LOGGER.warning('auto_update is ACTIVE and may slow significantly '
                           'the display.')
            _update_all_limb_models_with_build_type_attribute()


PymonkLimbsFix(get_toolbox_for(__file__))
