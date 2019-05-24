import logging
from qtpy import QtCore, QtGui
from supa.tools.lib.py_tools.automonk import graph_items
# reload(graph_items)


class Graph(QtWidgets.QGraphicsView):
    def __init__(self, control_center, char_instance):
        super(Graph, self).__init__()

        self.char_instance = None
        self.root = None
        self.root_node = None
        self.control_center = control_center
        self.sorted_items = []

        if char_instance:
            self.set_char_instance(char_instance)

        self.limb_nodes = {}
        self.margin = 0
        self.default_node_width = 60
        self.default_node_height = 30

        self.default_frame_width = 200
        self.default_frame_height = 200

        scene = QtWidgets.QGraphicsScene()
        scene.changed.connect(self._fit_scene_size)
        scene.selectionChanged.connect(self._scene_selection_changed)
        # self.setScene(scene)
        self.setDragMode(self.ScrollHandDrag)

        self.setScene(scene)
        self._init_scene()

    def _init_scene(self):
        self._draw_grid()

    # Private Methods
    def _init_logger(self, function_name):
        self.logging_basic_config = logging.basicConfig
        logger = logging.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(logging.INFO)
        return logger

    def _fit_scene_size(self):
        # Get items bounding rectangle
        self.scene().setSceneRect(self.scene().itemsBoundingRect())

    def _draw_grid(self):
        logger = self._init_logger('_draw_grid')

        grid_size = self.control_center.grid_size
        grid_step = self.control_center.grid_step

        logger.debug("Grid Size is set to: {}".format(grid_size))
        logger.debug("Grid Step is set to: {}".format(grid_step))

        # Draw Grid
        logger.debug("Drawing scene grid...")
        for i in range(grid_step, grid_size + grid_step, grid_step):
            for axis in [(1, 0), (0, 1)]:
                for direction in (1, -1):
                    value = i * direction
                    x_factor, y_factor = axis
                    x_coordinate = value * x_factor
                    y_coordinate = value * y_factor
                    text = self.scene().addText(str(value))
                    text.setPos(x_coordinate, y_coordinate)
                    text.setDefaultTextColor(QtGui.QColor('dimgrey'))

                    for limit, color in \
                            [
                                (grid_size, 'dimgrey'),
                                # (grid_step / 10, 'black'),
                            ]:
                        line_p1 = QtCore.QPoint(
                            x_coordinate - limit * y_factor,
                            y_coordinate - limit * x_factor)
                        line_p2 = QtCore.QPoint(
                            x_coordinate + limit * y_factor,
                            y_coordinate + limit * x_factor)
                        line = QtGui.QGraphicsLineItem(
                            line_p1.x(), line_p1.y(), line_p2.x(), line_p2.y())
                        line.setPen(QtGui.QColor(color))
                        self.scene().addItem(line)

        # Draw Landmark
        logger.debug("Drawing scene landmark...")
        pen = QtGui.QPen(QtGui.QColor('black'))
        pen.setWidth(2)
        line_x = QtGui.QGraphicsLineItem(-1 * grid_size, 0, grid_size, 0)
        line_x.setPen(pen)
        self.scene().addItem(line_x)
        line_y = QtGui.QGraphicsLineItem(0, -1 * grid_size, 0, grid_size)
        line_y.setPen(pen)
        self.scene().addItem(line_y)
        text = self.scene().addText(str(0))
        text.setPos(0, 0)
        text.setDefaultTextColor(QtGui.QColor('dimgrey'))

    def _draw_node(
            self,
            title='default_title',
            position_x=0,
            position_y=0,
            width=0,
            height=0,
            color=None,
            parent=None):

        logger = self._init_logger('_draw_segment')
        logger.setLevel(logging.DEBUG)
        logger.debug(
            "Drawing node '{}' at position ({},{})..."
            .format(title, position_x, position_y))
        logger.debug("With parent '{}'".format(parent))

        if not width:
            width = self.control_center.node_width
        if not height:
            height = self.control_center.node_height

        # Create new rect item
        rect = graph_items.AutomonkRect(
            position_x, position_y, width, height, parent)
        # rect = QtWidgets.QGraphicsRectItem(position_x, position_y, width, height)

        # Add this new rect item to the scene
        self.scene().addItem(rect)

        # Add some text label to the rectangle
        text = self.scene().addText(title, QtGui.QFont())
        text.setDefaultTextColor('black')
        font = QtGui.QFont()
        font.setBold(True)
        text.setFont(font)

        # Set this new text as child of rect
        text.setParentItem(rect)
        text.setPos(position_x, position_y)

        if color:
            logger.info('color: {}'.format(color))
            # q_color = QtGui.QColor(color[0], color[1], color[2])
            rect.setBrush(color)

        if not self.root_node:
            self.root_node = rect
        else:
            if parent:
                # parent.prepareGeometryChange()
                logger.debug('Setting rect parent to: {}...'.format(parent))
                rect.setParentItem(parent)
            else:
                rect.setParentItem(self.root_node)

        return rect

    def _draw_limb_node(
            self,
            title='default_title',
            position_x=0,
            position_y=0,
            width=0,
            height=0,
            color=None,
            parent=None):

        logger = self._init_logger('_draw_limb_node')
        if not width:
            width = self.control_center.node_width
        if not height:
            height = self.control_center.node_height

        # Create node #########################################################
        if parent:
            logger.debug(
                "Drawing limb_node with parent '{}'...".format(parent))
        node = self._draw_node(
            title=title,
            position_x=position_x,
            position_y=position_y,
            width=width,
            height=height,
            color=color,
            parent=parent)
        node.set_limb_node()

        logger.info('node: {}'.format(node))

        return node

    def _draw_controller_node(
            self,
            title='default_title',
            position_x=0,
            position_y=0,
            width=0,
            height=0,
            color=None,
            parent=None):

        logger = self._init_logger('_draw_controller_node')
        if not width:
            width = self.control_center.node_width
        if not height:
            height = self.control_center.node_height

        # Create node #########################################################
        if parent:
            logger.debug(
                "Drawing controller_node with parent '{}'...".format(parent))
        node = self._draw_node(
            title=title,
            position_x=position_x,
            position_y=position_y,
            width=width,
            height=height,
            color=color,
            parent=parent)
        node.set_controller_node()

        logger.info('node: {}'.format(node))

        return node

    def _draw_segment_node(
            self,
            title='default_title',
            position_x=0,
            position_y=0,
            color=None,
            parent=None):

        logger = self._init_logger('_draw_segment_node')
        if parent:
            logger.debug(
                "Drawing segment_node with parent '{}'...".format(parent))
        node = self._draw_node(
            title=title, position_x=position_x, position_y=position_y,
            width=self.default_node_width,
            height=self.default_node_height,
            color=color,
            parent=parent)

        return node

    def _draw_limb(
            self, limb_name, limb_instance, segments, color=None, parent=None):
        logger = self._init_logger('_draw_limb')
        logger.debug('Drawing limb {}...'.format(limb_name))
        logger.debug('limb_instance: {}'.format(limb_instance))
        logger.debug('segments: {}'.format(segments))

        margin = self.margin
        width = self.default_node_width
        height = self.default_node_height * segments
        if segments > 1:
            height += (segments * margin) + margin * 2
        limb_node = self._draw_limb_node(
            title=limb_name, width=width, height=height,
            color=color, parent=parent)
        self.limb_nodes[limb_node] = limb_instance

        increment = 0
        if segments > 1:
            increment = 1
            for segment in range(segments):
                str_increment = ''
                if increment:
                    str_increment = str(increment)
                segment_node = self._draw_segment_node(
                    title=("{}{}".format(limb_name, str_increment)),
                    position_y=self.default_node_height * segment,
                    color=None,
                    parent=limb_node)
                # self.limb_nodes[segment_node] = limb_instance
                increment += 1

    def _scene_selection_changed(self):
        logger = self._init_logger('_scene_selection_changed')
        selected_items = self.scene().selectedItems()
        logger.info('seleted_items: {}'.format(selected_items))

        if selected_items:
            # Remove any item that was de-selected
            for i in range(len(self.sorted_items) - 1, - 1, - 1):
                if not self.sorted_items[i].isSelected():
                    self.sorted_items.pop(i)
            # Add new items
            for item in self.scene().selectedItems():
                if item not in self.sorted_items:
                    self.sorted_items.append(item)
        else:
            del self.sorted_items[:]

        self.control_center.selected_limb_instances = []
        self.control_center.selected_graph_nodes = []

        logger.info('self.sorted_items:'.format(self.sorted_items))

        if self.sorted_items:
            for selected_item in self.sorted_items:
                logger.debug('selected_item: {}...'.format(selected_item))
                instance = self._get_instance_from_node(selected_item)
                logger.debug('instance: {}...'.format(instance))
                if not instance:
                    logger.error(
                        "Unable to get any instance from "
                        "Selected QGraphicsItem {}."
                        .format(selected_item))
                self.control_center.selected_graph_nodes.append(selected_item)
                self.control_center.selected_limb_instances.append(instance)

    def _get_instance_from_node(self, graph_node):
        logger = self._init_logger('_get_instance_from_node')
        logger.debug('self.limb_nodes:')
        for key, value in self.limb_nodes.iteritems():
            logger.debug('  - key: {}     ||    value: {}'.format(key, value))

        instance = self.limb_nodes.get(graph_node, None)
        logger.debug('instance: {}'.format(instance))
        return instance

    def _get_node_from_instance(self, searched_limb_instance):
        logger = self._init_logger('_get_node_from_instance')
        logger.setLevel(logging.DEBUG)
        logger.debug(
            'Searching for graph node associated with {}...'
            .format(searched_limb_instance))
        corresponding_graph_node = None
        for graph_node, limb_instance in self.limb_nodes.iteritems():
                if limb_instance == searched_limb_instance:
                    corresponding_graph_node = graph_node
                    logger.debug(
                        'Found corresponding_graph_node: {}'
                        .format(corresponding_graph_node))

        return corresponding_graph_node

    # Public Methods
    def set_char_instance(self, char_instance):
        logger = self._init_logger('set_char_instance')

        self.char_instance = char_instance
        logger.debug('self.char_instance: {}'.format(self.char_instance))

        self.root = self.char_instance.root
        logger.debug('self.root: {}'.format(self.root))

    def delete_limb_node(self, limb_node):
        logger = self._init_logger('delete_limb_node')
        logger.setLevel(logging.DEBUG)
        logger.debug('Deleting limb node {}...'.format(limb_node))
        del self.limb_nodes[limb_node]
        self.scene().removeItem(limb_node.line)
        self.scene().removeItem(limb_node)

    def reparent(self, child, parent):
        self.delete_limb_node(child)

    def update(self, limb_name, limb_instance, segments, color):
        QColor = None
        parent = None
        if color:
            QColor = QtGui.QColor(color)
        parent_limb = limb_instance.get_parent()
        # Get 'parent_graph_node' from 'parent_limb_instance'
        if parent_limb:
            parent = self._get_node_from_instance(parent_limb)
        if not parent and self.control_center.selected_graph_nodes:
            parent = self.control_center.selected_graph_nodes[-1]
        segments = limb_instance.get_segments()
        self._draw_limb(
            limb_name, limb_instance, segments, QColor,
            parent=parent)

    def draw_controllers(self, controllers_config={}):
        if controllers_config:
            x = 0
            y = 0
            for controller, config in controllers_config.iteritems():
                color = config.get('color')
                range_color = [c * 255 for c in color]

                self._draw_controller_node(
                    title=controller,
                    position_x=x,
                    position_y=y,
                    width=self.default_node_width,
                    height=self.default_node_height,
                    color=range_color,
                    parent=None)
                x += self.default_node_width
                y += self.default_node_height
