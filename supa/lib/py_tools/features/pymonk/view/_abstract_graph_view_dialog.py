from typing import Type

from qtpy.QtCore import QPoint
from qtpy.QtGui import QPixmap, QPen, QColor
from qtpy.QtWidgets import QGraphicsLineItem, QGraphicsRectItem

from smks_core.src.logging import LOGGER
from smks_core.src.python.maths.vectors.data_formats import (Vector2,
                                                             IntegerColor)
from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.features.pymonk.view._abstract_view_dialog import (
    _AbstractViewDialog)

from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.background_pixmap import \
    BackgroundGraphicsPixmapItem
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.badge_graph_nodes import \
    BadgeGraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.graph_node import \
    GraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.limb_graph_nodes import \
    LimbNode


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

    def get_limb_loc_from_node(self, *args, **kwargs):
        raise DeprecationWarning('Please stop using this')
        return self.asset_edit_widget.get_limb_loc_from_node(*args, **kwargs)

    def create_limb_node(self, parent: LimbNode = None, read_only: bool=True) \
            -> LimbNode:
        # Create
        node = LimbNode(parent=parent)
        # node = QGraphicsRectItem(parent=parent)
        self.scene.addItem(node)

        if not read_only:
            LOGGER.warning('To Fix later: node position changed signal')
            # TODO - FIX  # node.position_changed.connect(
            #         self.handle_node_position_changed)
            # node.position_changed.connect(self.node_position_changed.emit)
            # node.set_position_callback(self.controller.store_graph_position)
            # self.node_added.emit(node, limb.model)
            # TODO - FIX
        return node

    def draw_background(self,
                        path: str,
                        pos: QPoint,
                        scale: float) -> BackgroundGraphicsPixmapItem:
        """
        Draw a background image in the QGraphicsScene of the QGraphicsView.
        Args:
            path: Path to the background image.
            pos:
            scale:

        Returns:

        """
        check_type(path, str, 'path')
        image = QPixmap(path)
        pixmap_item = BackgroundGraphicsPixmapItem(image)
        pixmap_item.setPos(pos)
        pixmap_item.setScale(scale)

        if not self.read_only:
            LOGGER.warning('Please Implement pixmap position setting.')
            # pixmap_item.set_position_callback(
            #     self.controller.store_graph_position)
        # pixmap_item.setZValue(-1)  # Move to the back

        self.addItem(pixmap_item)
        # scene.setSceneRect(image.rect())
        return pixmap_item

    def add_badge(self, badge_type: Type[BadgeGraphNode],
                  parent: GraphNode=None) -> BadgeGraphNode:
        """
        Cast a badge instance of given badge_class type, with given label, and
        point coordinates, with optional parent
        Args:
            badge_type: BadgeGraphNode type.
            parent: optional parent node.

        Returns:
            New badge instance of specified type
        """
        badge = badge_type(parent=parent)
        self.scene.addItem(badge)
        return badge

    def draw_relationship(self, parent: GraphNode, child: GraphNode,
                          color: IntegerColor):
        self.current_graph.draw_edge(parent, child, color)

    def clear_graph(self):
        """Clear the QGraphicsScene"""
        self.scene.clear()

    def draw_background(self,
                        path: str,
                        pos: Vector2,
                        scale: float):
        check_type(path, str, 'path')
        check_type(pos, Vector2, 'pos')
        check_type(scale, float, 'scale')
        self.scene.draw_background(path, QPoint(pos), scale)

    def draw_line(self, p1: Vector2, p2: Vector2, color: IntegerColor):
        line = QGraphicsLineItem(p1.x, p1.y, p2.x, p2.y)
        line.setPen(QPen(QColor(*color)))
        self.scene.addItem(line)
        return line
