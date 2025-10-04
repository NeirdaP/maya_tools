"""Pymonk Panel Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class PymonkLimbsFixTool(AMTool):
    """
    <p>
    <h3>Pymonk Panel</h3>
    <br>
    <b><i>
    Fix Old Pymonk Limbs wich lack build_type attribute.
    </i></b>
    </p>
    """
    _icon_name = "patch"

    _model = None
    _view = None
    _controller = None

    def title(self):
        """Tool Title."""
        return 'Pymonk'

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run Tool."""
        from maya import cmds
        from smks_core.src.logging.singletons import LOGGER
        from pymonk.src.core.maya.maya_limb_models.utils import (
            _update_all_limb_models_with_build_type_attribute)

        auto_update = not cmds.ls('*.build_type')
        if auto_update:
            LOGGER.warning('auto_update is ACTIVE and may slow significantly '
                           'the display.')
            _update_all_limb_models_with_build_type_attribute()
