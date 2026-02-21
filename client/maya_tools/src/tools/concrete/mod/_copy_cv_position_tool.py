"""Copy Cv Position Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class CopyCvPositionTool(AMTool):
    """
    <p>
    <h3>Copy Cv Position</h3>
    <br>
    <b><i>
    Copy Local CVs positions from one curve to another
    </b></i>
    </p>
    """
    def title(self):
        return self.__class__.__name__

    @property
    def icon_name(self):
        return "copy_cv_position"

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()

        from smks_core.src.maya.core.nodes.dag.shapes.enums import (
            MayaShapeType)
        from smks_core.src.maya.rigging.curve_tools import copy_cv_position
        from smks_core.src.maya.core.nodes.selection_utils import (
            get_selected_transforms_of_shape_type)

        # selection.track_select_order()
        # logger.info('selected_curves: {}'.format(selected_curves))

        copy_cv_position(get_selected_transforms_of_shape_type(
                MayaShapeType.NURBS_CURVE, ordered_selection=True))

        print("Done")
