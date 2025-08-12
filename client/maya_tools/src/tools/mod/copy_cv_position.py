"""Copy Cv Position Module."""
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool
from smks_core.src.maya.rigging.curve_tools import copy_cv_position
from smks_core.src.maya.scene._selection import (
    get_selected_items_of_shape_type)


class CopyCvPosition(AMTool):
    """
    <p>
    <h3>Copy Cv Position</h3>
    <br>
    <b><i>
    Copy Local CVs positions from one curve to another
    </b></i>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super().__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "copy_cv_position"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)

        # selection.track_select_order()
        # logger.info('selected_curves: {}'.format(selected_curves))

        copy_cv_position(get_selected_items_of_shape_type(
                MayaShapeType.NURBS_CURVE, ordered_selection=True))

        print("Done")


CopyCvPosition(get_toolbox_for(__file__))
