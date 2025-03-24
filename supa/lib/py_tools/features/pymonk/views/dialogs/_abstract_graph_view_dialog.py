from typing import Type

from qtpy.QtCore import QPoint

from smks_core.src.python.maths.vectors.data_formats import (Vector2)
from smks_core.src.colors.data_formats import IntegerColor
from supa.lib.py_tools.features.pymonk.views.blocks.body.pymonk_body_widget import \
    PymonkBodyWidget
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views.graph_items.badge_graph_nodes import \
    BadgeGraphNode
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views.graph_items.graph_node import \
    GraphNode
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views.graph_items.limb_graph_nodes import \
    LimbNode
from supa.lib.py_tools.features.pymonk.views.dialogs._abstract_view_dialog import (
    _AbstractViewDialog)


class _AbstractGraphViewDialog(_AbstractViewDialog):
    """
    Abstract view dialog.

    This class provides an abstract base class for view dialogs, which are
    responsible for displaying and interacting with Pymonk assets.

    **Attributes:**

    * `_controller` ([`Controller`]): The controller for this dialog.
    * `menu` ([`QMenu`]): The context menu for this dialog.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    dialog.
    * `set_asset_name`(asset_name: str): Sets the asset name for this dialog.
    * `fit_view`(): Fits the view to the current asset.
    * `place_and_open_context_menu`(menu: `QMenu`): Places and opens the
    context menu for this dialog.
    """

    # Make this unique enough if using it to clear previous instance!
    ui_name = '_abstract_graph_view_dialog'
    icon_name = 'pymonk_yellow'

    _body: PymonkBodyWidget = None

    @property
    def _scene(self):
        return self._body.scene

    def get_limb_loc_from_node(self, *args, **kwargs):
        raise DeprecationWarning('Please stop using this')
        return self.asset_edit_widget.get_limb_loc_from_node(*args, **kwargs)

    def create_limb_node(self, parent: LimbNode, read_only: bool=True):
        return self._scene.draw_limb(parent, read_only=read_only)

    def add_badge(self, badge_type: Type[BadgeGraphNode],
                  parent: GraphNode=None):
        return self._scene.draw_badge(badge_type, parent=parent)

    def draw_background(self, path: str, pos: Vector2, scale: float):
        return self._scene.draw_background(path, QPoint(pos), scale)

    def draw_line(self, p1: Vector2, p2: Vector2, color: IntegerColor):
        return self._scene.draw_line(p1, p2, color)

    def draw_relationship(self, parent: GraphNode, child: GraphNode,
                          color: IntegerColor):
        return self._scene.draw_relationship(parent, child, color)
