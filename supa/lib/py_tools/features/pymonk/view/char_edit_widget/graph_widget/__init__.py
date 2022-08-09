import math
import pprint
from six import string_types
from smks_core.logging import LOGGER, Indent
from qtpy import QtGui, QtCore, QtWidgets
from supa.lib.py_tools.qt import smart_widgets as sw
from . import graph_node, graph_edge
from .context_menus import CharacterContextMenu, LimbContextMenu


class GraphWidget(sw.SortedGraphicsView, sw.GridGraphicsView):
    @staticmethod
    def get_q_color(color):
        color_dict = {
            'green': QtCore.Qt.darkGreen,
            'blue': QtCore.Qt.darkBlue,
            'red': QtCore.Qt.darkRed,
        }
        return color_dict.get(color, QtCore.Qt.darkYellow)

    def __init__(self, *args, **kwargs):
        super(GraphWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self.grid_size = 10
        self.grid_step = 10

        self._nodes = {}
        self._nodes_position = {}
        self._nodes_size = {}
        self.char_name = ''

        self.menu = None

        # Set of graph_node items that are hovered by the mouse.
        self._hovered_graph_nodes = set()

        # Context Menu
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._place_context_menu)

        # Scene
        scene = QtWidgets.QGraphicsScene(self)
        scene.setItemIndexMethod(QtWidgets.QGraphicsScene.NoIndex)
        # scene.setSceneRect(-200, -200, 400, 400)
        self.setScene(scene)
        self.setCacheMode(QtWidgets.QGraphicsView.CacheBackground)
        self.setRenderHint(QtGui.QPainter.Antialiasing)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QtWidgets.QGraphicsView.AnchorViewCenter)
        self.setDragMode(self.ScrollHandDrag)
        scene.selectionChanged.connect(self._scene_selection_changed)

        self.scale(0.8, 0.8)
        self.setMinimumSize(400, 400)
        self.setWindowTitle(self.tr("Pymonk"))

        self.landmark_items = self.draw_landmarks(
            grid_size=self.grid_size,
            grid_step=self.grid_step)

    @property
    def controller(self):
        return self._controller

    @property
    def nodes(self):
        return self._nodes.keys()

    @property
    def nodes_position(self):
        return self._nodes_position

    @property
    def nodes_size(self):
        return self._nodes_size

    @property
    def hovered_graph_nodes(self):
        """
        Return the private _hovered_items attribute set including every
        currently hovered graph_node
        :return:
        :rtype:
        """
        LOGGER.debug('self._hovered_graph_nodes: {}'.format(
            self._hovered_graph_nodes))
        return self._hovered_graph_nodes

    @property
    def hovered_limbs(self):
        """
        Return a list of LimbLoc instances associated with hovered graph_node
        from the graphics view
        :return: list of LimbLoc instances associated with hovered graph nodes
        :rtype: list
        """
        ind = Indent(0)
        LOGGER.debug('Getting hovered limbs...')
        hovered_limbs = []
        LOGGER.debug('self.hovered_graph_nodes: {}'.format(
            self.hovered_graph_nodes))
        for graph_node in self.hovered_graph_nodes:
            LOGGER.debug('{}- {}'.format(ind.nt(1), graph_node))
            limb_loc = self._nodes.get(graph_node)
            LOGGER.debug('{}LimbLoc -> {}'.format(ind.nt(2), limb_loc))
            hovered_limbs.append(limb_loc)
        return [self._nodes.get(_) for _ in self.hovered_graph_nodes]

    def add_hovered_graph_node(self, item):
        """
        Allow graph_nodes to declare themselves everytime they are hovered by
        the mouse.
        :param item:
        :type item:
        :return:
        :rtype:
        """
        self._hovered_graph_nodes.add(item)

    def remove_hovered_graph_node(self, item):
        """
        Allow graph_nodes to declare that they are no longer hovered by the
        mouse.
        :param item:
        :type item:
        :return:
        :rtype:
        """
        self._hovered_graph_nodes.remove(item)

    # Private methods #########################################################
    def _place_context_menu(self):
        LOGGER.debug('hovered_graph_nodes: {}'.format(self.hovered_graph_nodes))
        LOGGER.debug('hovered_limbs: {}'.format(self.hovered_limbs))
        if not self.hovered_graph_nodes:
            LOGGER.info('character context_menu')
            self.menu = CharacterContextMenu(self.controller)
        else:
            LOGGER.info('limb context_menu')
            self.menu = LimbContextMenu(hovered_limbs=self.hovered_limbs,
                                        controller=self.controller)
        self.menu.popup(QtGui.QCursor.pos())
        position = self.menu.pos()
        self.menu.move(position.x() + 1, position.y() + 1)

    def _scene_selection_changed(self):
        self.controller.set_current_limbs(self.get_selected_limb_locs())

    def _draw_limbs(self, graph_dict, parent_node=None, indent=0):
        """
        Recursive function that goes through all limbs described in given
        graph_dict and then runs itself on each child from the children key.
        :param graph_dict: dict of necessary info to draw each limb node
        :type graph_dict: dict
        :param parent_node: parent node, optional
        :type parent_node: QGraphicsItem
        :param indent:
        :type indent:
        :return:
        :rtype:
        """
        ind = Indent(indent)
        for limb_type, node_dict in graph_dict.iteritems():
            if not isinstance(limb_type, string_types):
                raise TypeError('Expected a string, got {} ({})'.format(
                    limb_type, type(limb_type)))
            if not isinstance(node_dict, dict):
                raise TypeError('Expected a dict, got {} ({})'.format(
                    node_dict, type(node_dict)))
        LOGGER.info('drawing limbs...')

        LOGGER.info("limb_type: '{}'".format(limb_type))
        LOGGER.info("node_dict: '{}'".format(node_dict))
        LOGGER.info("parent_node: '{}'".format(parent_node))

        limb_loc = node_dict.get('limb_loc')
        LOGGER.info("limb_loc: '{}'".format(limb_loc))
        # Get Limb instance
        node = self.create_node(limb_loc=limb_loc, parent_node=parent_node)
        LOGGER.debug("{}node: '{}'".format(ind.nt(3), node))

        relative_offset = node_dict.get('offset')
        LOGGER.info("{}relative_offset: '{}'".format(
            ind.nt(3), relative_offset))

        # Get position from parent's position
        position = QtCore.QPointF(*relative_offset)
        if parent_node:
            position += parent_node.pos()
        LOGGER.info("{}position: '{}'".format(ind.nt(3), position))

        direction = node_dict.get('direction')
        LOGGER.info("{}direction: '{}'".format(ind.nt(3), direction))

        # Set new node's position
        LOGGER.debug("{}Applying node position...".format(ind.nt(2)))
        node.setPos(position)
        node.update_edges()

        # Register Node (to allow synchronisation from node to instance)
        self._register_node(node, limb_loc)

        # Get segments
        segments = node_dict.get('segments', None)

        # Set Segments
        if segments:
            node.set_segments(segments)

        # Recursively draw Children (if any)
        children = node_dict.get('children', [])
        if children:
            for child in children:
                LOGGER.debug("{}child: '{}'".format(ind.nt(4), child))
                self._draw_limbs(child, parent_node=node)

    def _register_node(self, node, limb_loc):
        """
        Register a node with an associated limb_loc to allow selection from
        one to another
        """
        self._nodes[node] = limb_loc

    def get_limb_loc_from_node(self, node):
        return self._nodes.get(node)

    # Subclassed methods ######################################################
    def keyPressEvent(self, event):
        key = event.key()

        if key == QtCore.Qt.Key_Up:
            self.centerNode.moveBy(0, -20)
        elif key == QtCore.Qt.Key_Down:
            self.centerNode.moveBy(0, 20)
        elif key == QtCore.Qt.Key_Left:
            self.centerNode.moveBy(-20, 0)
        elif key == QtCore.Qt.Key_Right:
            self.centerNode.moveBy(20, 0)
        elif key == QtCore.Qt.Key_Plus:
            self.scaleView(1.2)
        elif key == QtCore.Qt.Key_Minus:
            self.scaleView(1 / 1.2)
        elif key == QtCore.Qt.Key_Space:
            pass
        else:
            QtWidgets.QGraphicsView.keyPressEvent(self, event)

    def wheelEvent(self, event):
        self.scaleView(math.pow(2.0, event.delta() / 240.0))

    def drawBackground(self, painter, rect):
        LOGGER.debug('drawBackground')

        # Text.
        textRect = QtCore.QRectF(
            self.sceneRect().left() + 4,
            self.sceneRect().top() + 4,
            self.sceneRect().width() - 4,
            self.sceneRect().height() - 4)
        message = self.tr(self.char_name)

        font = painter.font()
        font.setBold(True)
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(QtCore.Qt.green)
        painter.drawText(textRect, message)

    def scaleView(self, scale_factor):
        factor = self.matrix().scale(scale_factor, scale_factor).mapRect(
            QtCore.QRectF(0, 0, 1, 1)).width()

        if factor < 0.07 or factor > 100:
            return

        self.scale(scale_factor, scale_factor)

    # Public methods ##########################################################
    def create_node(self, limb_loc, parent_node=None):
        color, label = limb_loc.get_graph_info()
        # Check parameters
        if not limb_loc:
            raise NameError('Expected a limb_loc, got {}'.format(limb_loc))
        if not color:
            raise AttributeError('Expected a color, got {}'.format(color))
        if not label:
            raise AttributeError('Expected a label, got {}'.format(label))
        if not parent_node:
            LOGGER.warning('limb_loc {} has no parent.'.format(limb_loc))

        # Create node
        node = graph_node.Node(self, label=label)
        self.scene().addItem(node)

        # color =
        # q_color = self.get_q_color(color)
        node.set_node_color(color)

        if parent_node:
            self.scene().addItem(graph_edge.Edge(parent_node, node))
        self._register_node(node, limb_loc)
        return node

    def get_limb_position(self, limb_instance):
        return self.nodes_position.get(limb_instance, [0, 0])

    def clear_nodes(self):
        self._nodes = {}

    def get_limb_loc_from_node(self, node):
        """
        Return a limb loc instance from a name
        :param node:
        :type node:
        :return:
        :rtype:
        """
        limb_loc_name = self._nodes.get(node)
        limb_loc = self.controller.get_limb_loc_from_name(limb_loc_name)
        return limb_loc

    def get_node_from_instance(self, limb_instance):
        found_node = None
        for node, registered_instance in self._nodes.iteritems():
            if registered_instance is limb_instance:
                found_node = node
        return found_node

    def get_limb_node_from_name(self, name, indent=0):
        ind = Indent(indent)
        LOGGER.debug('Getting limb_node from name: {}...'.format(name))
        limb_node = None
        LOGGER.debug('{}Looking through {} nodes...'.format(
            ind.nt(1), len(self._nodes)))
        for node, registered_instance in self._nodes.iteritems():
            LOGGER.debug('{}- {}'.format(ind.nt(2), node))
            LOGGER.debug('{}{}'.format(ind.nt(3), registered_instance))

            LOGGER.debug(
                "{}Checking if name '{}' is the same as "
                "registered_instance.name '{}'".format(
                    ind.nt(3), name, registered_instance.name))
            if name == registered_instance.name:
                limb_node = node
        LOGGER.debug('limb_node: {}'.format(limb_node))
        return limb_node

    def draw_char(self, hierarchy_dict):
        # separator = '-' * 80

        # LOGGER.debug('\n{}\nhierarchy_dict:'.format(separator))
        # if LOGGER.level == LOGGER.DEBUG:
        # pprint.pprint(hierarchy_dict)
        # LOGGER.debug('{}'.format(separator))

        # Re-init scene
        self.scene().clear()
        self.clear_nodes()
        self.draw_landmarks()
        self.parent_node = None

        if hierarchy_dict:
            pprint.pprint(hierarchy_dict)
            LOGGER.info('Drawing char {}...'.format(hierarchy_dict.keys()))
            self._draw_limbs(hierarchy_dict)

    def get_selected_limb_locs(self, indent=0):
        ind = Indent(indent)
        limb_locs = []
        for i, item in enumerate(self.sorted_selected_items):
            LOGGER.debug('{} - [{}] {}'.format(ind.nt(1), i, item))
            # limb_locs.append(self.get_limb_loc_from_node(item))
            limb_locs.append(self._nodes.get(item))
            LOGGER.debug('{}{}'.format(ind.nt(2), i, limb_locs))
        LOGGER.info('returning selected_limb_locs: {}'.format(limb_locs))
        for limb_loc in limb_locs:
            LOGGER.info('- {}'.format(limb_loc))
        return limb_locs

    # def apply_graph_config(self, config_dict, indent=0):
    #     ind = Indent(indent)
    #     for limb_name, position in config_dict.iteritems():
    #         LOGGER.debug('{}- limb_name: {}'.format(ind.nt(1), limb_name))
    #         LOGGER.debug('{}- position: {}'.format(ind.nt(1), position))
    #         limb_node = self.get_limb_node_from_name(limb_name)
    #         LOGGER.debug('{}- limb_node: {}'.format(ind.nt(2), limb_node))
    #         if limb_node:
    #             LOGGER.debug('{}position: {}'.format(ind.nt(3), position))
    #             limb_node.setPos(QtCore.QPointF(*position))
    #             limb_node.update_edges()
    #
    # def apply_limbs_config(self, config_dict, indent=0):
    #     ind = Indent(indent)
    #     for limb_name, position in config_dict.iteritems():
    #         limb_node = self.get_limb_node_from_name(limb_name)
    #         if limb_node:
    #             LOGGER.debug('{}- limb_node: {}'.format(ind.nt(1), limb_node))
    #             LOGGER.debug('{}- position: {}'.format(ind.nt(1), position))
    #             LOGGER.debug('{}Got position: {}'.format(ind.nt(3), position))
    #             limb_node.setPos(QtCore.QPointF(*position))
    #             limb_node.update_edges()

    def set_limb_graph_position(self, node, graph_position):
        limb_loc = self.get_limb_loc_from_node(node)
        self.controller.set_limb_graph_position(limb_loc, graph_position)

    def set_controller(self, controller):
        self._controller = controller
