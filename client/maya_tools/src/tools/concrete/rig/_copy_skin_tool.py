from maya_tools.src.tools.abstract.am_tool import AMTool
from smks_core.src.qt.decorators import show_error_dialog


class CopySkinTool(AMTool):
    """
    <p>
    <h3>Copy Skin</h3>
    <br>
    <b><i>
    Select destination items and then a source skinned item last.
    </b></i>
    </p>
    """
    _icon_name = "copy_skin"

    @property
    def selected_items(self):
        from smks_core.src.pymel.core.nodes.selection import get_selected_items
        selected_items = get_selected_items()
        if not selected_items:
            raise RuntimeError(
                'Select destination item(s) and then a source skinned item '
                'last.')
        return selected_items

    @property
    def source_geo(self):
        return self.selected_items[-1]

    @property
    def destination_geometries(self):
        return self.selected_items[:-1]

    def color(self):
        return self.ToolColor.YELLOW

    @show_error_dialog
    def run(self):
        super().run()

        # from smks_core.maya.deformers.skin_clusters.concrete import copy_skin
        #
        # source_geo = self.source_geo
        # for destination_geo in self.destination_geometries:
        #     copy_skin(source_geo=source_geo, destination_geo=destination_geo)
        # from smks_core.src.maya.facades.rigging_facade import (
        #     MayaRiggingFacade)
        from pymonk.src.pymel.ui.skin_view_model import SkinViewModel
        controller = SkinViewModel()
        controller.copy_skin()
