import weakref
from smks_core.logging import LOGGER
from qtpy import QtCore, QtGui, QtWidgets

from supa.lib.py_tools.qt import smart_widgets as sw


class AbstractGraphNode(sw.SortableGraphicsItem):
    """
    Abstract Graph Node used in Pymonk Graph view. Can have Edges linking
    toward children nodes and updates some model attributes when selected by
    user.
    Attributes:
        - color
        - graph
    Properties:
        - controller
        - model
        - label
    Methods:
        - set_controller
        - set_model
        - set_node_color
        - add_edge
        - update_edges
    subclassed event methods:
        - mousePressEvent
        - mouseReleaseEvent
        - hoverEnterEvent
        - hoverLeaveEvent
        - mouseDoubleClickEvent
    """
    Type = QtWidgets.QGraphicsItem.UserType + 1

    def __init__(self, graph_widget, label=None, *args, **kwargs):
        super(AbstractGraphNode, self).__init__(*args, **kwargs)
        self._controller = None
        self._model = None
        self._edges = []  # should it be stored in the model instead?
        # Label
        self._label = label if label else 'new_node#'

        # Color
        self.color = QtCore.Qt.yellow
        self.graph = graph_widget

        self.setToolTip(self.label)

        self.newPos = QtCore.QPointF()
        self.setFlag(QtWidgets.QGraphicsItem.ItemIsMovable)
        self.setFlag(QtWidgets.QGraphicsItem.ItemIsSelectable)
        self.setFlag(QtWidgets.QGraphicsItem.ItemSendsGeometryChanges)
        self.setCacheMode(self.DeviceCoordinateCache)
        self.setZValue(1)
        self.setAcceptHoverEvents(True)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    @property
    def label(self):
        return self._label.capitalize()

    def set_controller(self, controller):
        self._controller = controller

    def set_model(self, model):
        self._model = model

    def set_node_color(self, color):
        self.color = self.graph.get_q_color(color)
        LOGGER.debug(f'self.color: {self.color}')

    def add_edge(self, edge):
        self._edges.append(weakref.ref(edge))
        edge.adjust()

    def edges(self):
        return self._edges

    def update_edges(self):
        for edge in self._edges:
            edge().adjust()

    def itemChange(self, change, value):
        """
        Subclassing of built function that watches any change on Graph items.
        If an item position change occurs, update the edges linking the nodes
        together.
        :param change: type of change
        :type change:
        :param value:
        :type value:
        :return: inherited return value from mother class.itemChange method
        :rtype: Unknown
        """
        LOGGER.debug(f'change: {change}')
        LOGGER.debug(f'value: {value}')
        if change == QtWidgets.QGraphicsItem.ItemPositionChange:
            self.update_edges()

            # store position change
            position = (value.x(), value.y())
            node_size = (
                self.boundingRect().width(),
                self.boundingRect().height())

            self.model.add_position_to_update(self, position)
            self.controller.set_pymel_limb_graph_position()

            self.model.add_size_to_update(self, node_size)
            self.controller.set_pymel_graph_size()
        return super(AbstractGraphNode, self).itemChange(change, value)

    def mousePressEvent(self, event):
        self.update()
        QtWidgets.QGraphicsItem.mousePressEvent(self, event)

    def mouseReleaseEvent(self, event):
        self.update()
        QtWidgets.QGraphicsItem.mouseReleaseEvent(self, event)

    def hoverEnterEvent(self, event):
        QtWidgets.QGraphicsItem.hoverEnterEvent(self, event)
        self.model.add_hovered_graph_node(self)

    def hoverLeaveEvent(self, event):
        QtWidgets.QGraphicsItem.hoverLeaveEvent(self, event)
        self.model.remove_hovered_graph_node(self)

    def mouseDoubleClickEvent(self, event):
        self.controller.set_pymel_limb_attributes()
