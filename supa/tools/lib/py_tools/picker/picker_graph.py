import math
import logging
from qtpy import QtCore, QtGui, QtWidgets
from supa.tools.lib.py_tools.picker import model
from supa.tools.lib.py_tools.picker import graph_items

reload(model)
reload(graph_items)

SETTINGS = model.Model.SETTINGS
SPACE = ' ' * 4
LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class PickerGraph(QtWidgets.QGraphicsView):
    @staticmethod
    def _get_controller_color(controllers_dict, controller):
        logger = logging.getLogger('_get_controller_color')
        logger.setLevel(logging.INFO)

        default_color = SETTINGS.get('default_color')
        logger.debug('default_color: {}'.format(default_color))
        return controllers_dict.get(controller, default_color)

    def __init__(self, control_center, parent=None):
        super(PickerGraph, self).__init__(parent=parent)
        self.control_center = control_center
        self.rect_items = {}
        self.grid_items = {}
        self.grid_instances = []

        self.row_simplified_grid_instances = []
        self.column_simplified_grid_instances = []
        self.row_column_simplified_grid_instances = []

        self.grid_step = SETTINGS.get('grid_step')
        self.landmark_items = []

        scene = QtWidgets.QGraphicsScene()
        scene.changed.connect(self._fit_scene_size)
        scene.selectionChanged.connect(self._scene_selection_changed)
        self.setScene(scene)
        self.viewport().installEventFilter(self)

    def wheelEvent(self, event):
        logger = logging.getLogger('wheelEvent')
        logger.setLevel(logging.INFO)
        # Zoom Factor
        zoomInFactor = 1.25
        zoomOutFactor = 1 / zoomInFactor

        # Set Anchors
        self.setTransformationAnchor(QtWidgets.QGraphicsView.NoAnchor)
        self.setResizeAnchor(QtWidgets.QGraphicsView.NoAnchor)

        # Save the scene pos
        oldPos = self.mapToScene(event.pos())

        # Zoom
        if event.delta() > 0:
            zoomFactor = zoomInFactor
        else:
            zoomFactor = zoomOutFactor
        self.scale(zoomFactor, zoomFactor)

        # Get the new position
        newPos = self.mapToScene(event.pos())

        # Move scene to old position
        delta = newPos - oldPos
        self.translate(delta.x(), delta.y())

        # Get new scale
        new_scale = self.transform().m11()
        logger.debug('{}new_scale: {}'.format(SPACE, new_scale))

    def resizeEvent(self, event):
        logger = logging.getLogger('resizeEvent')
        logger.setLevel(logging.INFO)
        logger.debug('event: {}'.format(event))
        transform = self.transform()
        logger.debug('transform: {}'.format(transform))
        bbox = self.scene().itemsBoundingRect()
        logger.debug('bbox: {}'.format(bbox))

    def eventFilter(self, source, event):
        if event.type() == QtCore.QEvent.MouseButtonPress:
            if event.button() is QtCore.Qt.MiddleButton:
                self.setDragMode(self.ScrollHandDrag)
                press_event = QtGui.QMouseEvent(
                    event.type(),
                    event.pos(),
                    QtCore.Qt.MouseButton.LeftButton,
                    QtCore.Qt.MouseButton.LeftButton,
                    QtCore.Qt.KeyboardModifier.NoModifier)
                self.mousePressEvent(press_event)
            elif event.button() is QtCore.Qt.LeftButton:
                self.setDragMode(self.DragMode.RubberBandDrag)
        return QtWidgets.QWidget.eventFilter(self, source, event)

    def _fit_scene_size(self):
        # Get items bounding rectangle
        self.scene().setSceneRect(self.scene().itemsBoundingRect())

    def _scene_selection_changed(self):
        selected_items = self.scene().selectedItems()
        LOGGER.debug('selected_items: {}'.format(selected_items))
        controllers_to_select = []
        for item in selected_items:
            controllers_to_select.append(self.rect_items.get(item))
        self.control_center.select_controllers(controllers_to_select)

    def _draw_controller(self, coordinates, controller, q_color):
        logger = logging.getLogger('_draw_controller')
        logger.setLevel(logging.INFO)

        logger.debug('controller: {}'.format(controller))

        new_node = graph_items.ControllerNode(
            coordinates,
            grid_step=self.grid_step,
            label=controller,
            color=q_color)
        LOGGER.debug('Created new_node {}'.format(new_node))
        self.scene().addItem(new_node)

        if False:
            new_label = graph_items.ControllerLabel(controller)
            self.scene().addItem(new_label)

        LOGGER.debug('Added new_node and new_label to the scene.')
        return new_node

    def draw_landmarks(self):
        logger = logging.getLogger('draw_landmarks')
        logger.setLevel(logging.INFO)

        grid_size = SETTINGS.get('grid_size') * self.grid_step

        logger.debug("SETTINGS: {}".format(SETTINGS))

        logger.debug("Grid Step is set to: {}".format(self.grid_step))
        logger.debug("Grid Size is set to: {}".format(grid_size))

        self.landmark_items = []

        # Draw Grid
        grid_range = range(
            self.grid_step, grid_size + self.grid_step, self.grid_step)
        logger.debug("Drawing scene grid...")
        for i in grid_range:
            for axis in [(1, 0), (0, 1)]:
                for direction in (1, -1):
                    value = i * direction
                    x_factor, y_factor = axis
                    x_coordinate = value * x_factor
                    y_coordinate = value * y_factor

                    for limit, color in \
                            [
                                (grid_size, 'dimgrey'),
                            ]:
                        line_p1 = QtCore.QPoint(
                            x_coordinate - limit * y_factor,
                            y_coordinate - limit * x_factor)
                        line_p2 = QtCore.QPoint(
                            x_coordinate + limit * y_factor,
                            y_coordinate + limit * x_factor)
                        line = QtWidgets.QGraphicsLineItem(
                            line_p1.x(), line_p1.y(), line_p2.x(), line_p2.y())
                        line.setPen(QtGui.QColor(color))
                        self.scene().addItem(line)
                        self.landmark_items.append(line)

        # Draw Landmark
        logger.debug("Drawing scene landmark...")
        # pen = QtGui.QPen(QtGui.QColor('black'))
        line_x = QtWidgets.QGraphicsLineItem(-1 * grid_size, 0, grid_size, 0)
        line_y = QtWidgets.QGraphicsLineItem(0, -1 * grid_size, 0, grid_size)

        self.scene().addItem(line_x)
        self.scene().addItem(line_y)

        self.landmark_items.append(line_x)
        self.landmark_items.append(line_y)

    def fit_view(self):
        '''
        Sets the graph view so that it displays fully every visible item
        '''
        logger = logging.getLogger('fit_view')
        logger.setLevel(logging.INFO)

        # Define margin ratio 5% of the total area square root, by default
        margin_ratio = .05

        # Get View Size
        logger.debug("Get View Size...")
        logger.debug(
            '{}view_size().width(): {}'.format(SPACE, self.size().width()))
        logger.debug(
            '{}view_size().height(): {}'.format(SPACE, self.size().height()))

        # Get Item's boundingRect's width and height
        logger.debug("Get Item's boundingRect's width and height...")
        bbox_width = self.scene().itemsBoundingRect().width()
        bbox_height = self.scene().itemsBoundingRect().height()
        logger.debug('{}bbox_width: {}'.format(SPACE, bbox_width))
        logger.debug('{}bbox_height: {}'.format(SPACE, bbox_height))

        # Get prev scale value (assuming it's homothetic)
        logger.debug("Get previous scale value...")
        prev_scale = self.transform().m11()
        logger.debug('{}prev_scale: {}'.format(SPACE, prev_scale))

        # Calculate scaled bbox's width and height
        logger.debug("Calculate scaled bbox's width and height...")
        scaled_bbox_width = bbox_width * prev_scale
        scaled_bbox_height = bbox_height * prev_scale
        logger.debug(
            '{}bbox_width (scaled by {}): {}'.format(
                SPACE, prev_scale, scaled_bbox_width))
        logger.debug(
            '{}bbox_height (scaled by {}): {}'.format(
                SPACE, prev_scale, scaled_bbox_height))

        # Calculate margin
        logger.debug('Calculate margin...')
        margin = math.sqrt(
            scaled_bbox_width * scaled_bbox_height) * margin_ratio
        logger.debug('{}margin: {}'.format(SPACE, margin))

        # Calculate new scale_factor
        logger.debug('Calculate new scale_factor...')
        wanted_width = scaled_bbox_width + 2 * margin
        wanted_height = scaled_bbox_height + 2 * margin
        width_scale_factor = self.size().width() / wanted_width
        height_scale_factor = self.size().height() / wanted_height
        logger.debug(
            '{}width_scale_factor: {}'.format(SPACE, width_scale_factor))
        logger.debug(
            '{}height_scale_factor): {}'.format(SPACE, height_scale_factor))

        logger.debug('{}Using smaller value as scale_factor...'.format(SPACE))
        scale_factor = min([width_scale_factor, height_scale_factor])
        # scale_factor /= 2
        # scale_factor /= previous_scale
        logger.debug('{}scale_factor: {}'.format(SPACE * 2, scale_factor))

        # Apply scale_factor
        logger.debug('Applying scale_factor...')
        self.scale(scale_factor, scale_factor)

        # Get Item's boundingRect's width and height
        logger.debug("Getting Item's boundingRect's width and height...")
        bbox_width = self.scene().itemsBoundingRect().width()
        bbox_height = self.scene().itemsBoundingRect().height()
        logger.debug('{}bbox_width: {}'.format(SPACE, bbox_width))
        logger.debug('{}bbox_height: {}'.format(SPACE, bbox_height))

        # Get new_scale
        logger.debug("Getting new_scale...")
        new_scale = self.transform().m11()
        logger.debug('{}new_scale: {}'.format(SPACE, new_scale))

        # Calculate scaled bbox's width and height
        logger.debug("Calculating scaled bbox's width and height...")
        scaled_bbox_width = bbox_width * new_scale
        scaled_bbox_height = bbox_height * new_scale
        logger.debug(
            '{}bbox_width (scaled by {}): {}'.format(
                SPACE, new_scale, scaled_bbox_width))
        logger.debug(
            '{}bbox_height (scaled by {}): {}'.format(
                SPACE, new_scale, scaled_bbox_height))

    def initialize(self):
        self.draw_landmarks()
        self.fit_view()

    def get_grid_instances(self, ignore_empty_rows, ignore_empty_columns):
        logger = logging.getLogger('get_grid_instances')
        logger.setLevel(logging.INFO)

        instances = []
        if ignore_empty_rows and ignore_empty_columns:
            self.update_row_column_simplified_grid()
            instances = self.row_column_simplified_grid_instances
            logger.debug('using row_column_simplified_grid_instances...')
        elif ignore_empty_rows and not ignore_empty_columns:
            self.update_row_simplified_grid()
            instances = self.row_simplified_grid_instances
            logger.debug('using row_simplified_grid_instances...')
        elif ignore_empty_columns and not ignore_empty_rows:
            self.update_column_simplified_grid()
            instances = self.column_simplified_grid_instances
            logger.debug('using column_simplified_grid_instances...')
        else:
            instances = self.grid_instances
            logger.debug('using grid_instances...')

        logger.debug('using instances:')
        for instance in instances:
            logger.debug(
                '{}- {}:{}'.format(SPACE, instance, len(instance.cells)))
        return instances

    def draw_controllers(
            self,
            grid_instances=None,
            ignore_empty_rows=False,
            ignore_empty_columns=False):
        logger = logging.getLogger('draw_controllers')
        logger.setLevel(logging.INFO)

        self.scene().clear()
        self.landmark_items = []

        if not grid_instances and not self.grid_instances:
            logger.error('No grid instance to draw.')
            return False

        if grid_instances:
            logger.debug(
                'Using input grid_instances as new self.grid_instances.')
            self.grid_instances = list(grid_instances)

        grid_instances = self.get_grid_instances(
            ignore_empty_rows, ignore_empty_columns)

        redraw_landmarks = False
        if redraw_landmarks:
            self.draw_landmarks()

        pixel_offset_x = 0
        pixel_offset_y = 0
        self.rect_items = {}
        for g, grid_instance in enumerate(grid_instances):

            logger.debug('grid_instance: {}'.format(grid_instance))
            logger.debug(
                '{}cells ({}): {}'.format(
                    SPACE, grid_instance.cells, len(grid_instance.cells)))
            logger.debug('{}columns: {}'.format(SPACE, grid_instance.columns))
            logger.debug('{}rows: {}'.format(SPACE, grid_instance.rows))
            logger.debug('{}controllers: {}'.format(
                SPACE, grid_instance.controllers))
            logger.debug('{}color_dict: {}'.format(
                SPACE, grid_instance.color_dict))
            logger.debug('{}offset: {}'.format(SPACE, grid_instance.offset))

            grid_offset_x, grid_offset_y = grid_instance.offset
            pixel_offset_x += (
                grid_offset_x * grid_instances[g - 1].columns)
            pixel_offset_y += grid_offset_y * grid_instances[g - 1].rows
            pixel_offset = (pixel_offset_x, pixel_offset_y)
            logger.debug('{}pixel_offset: {}'.format(SPACE * 2, pixel_offset))

            logger.debug(
                "Drawing {}*{} grid ({} cells)...".format(
                    grid_instance.width(),
                    grid_instance.height(),
                    len(grid_instance.cells)))

            for i, cell_index in enumerate(grid_instance.cells):
                if cell_index > -1:
                    logger.debug(
                        '{}controller {}: cell_index: {}'
                        .format(SPACE, i, cell_index))

                    # Get controller name
                    controller = grid_instance.controllers[cell_index]
                    logger.debug(
                        "{}controller name: '{}'".format(
                            SPACE * 2, controller))

                    # Get controller color
                    color = grid_instance.color_dict.get(
                        controller, (128, 128, 128))
                    logger.debug("{}color: '{}'".format(SPACE * 2, color))
                    if color:
                        q_color = QtGui.QColor(*color)

                    # Get Coordinates
                    coordinates = grid_instance.get_coordinates(i)
                    x, y = coordinates
                    logger.debug(
                        "{}coordinates: {}".format(SPACE * 2, coordinates))

                    logger.debug('offsetting coordinates...')
                    new_x = x + pixel_offset_x
                    new_y = -y + pixel_offset_y
                    coordinates = (new_x, new_y)
                    logger.debug(
                        "{}offseted coordinates: {}".format(
                            SPACE * 2, coordinates))

                    # Draw controller node
                    new_node = self._draw_controller(
                        coordinates, controller, q_color)

                    self.rect_items[new_node] = controller
                    self.grid_items[new_node] = grid_instance

        self.fit_view()
        return True

    def update_row_simplified_grid(self):
        logger = logging.getLogger('update_row_simplified_grid')
        logger.setLevel(logging.INFO)

        # Initialize row_simplified_grid_instances if necessary
        if not self.row_simplified_grid_instances:
            self.row_simplified_grid_instances = \
                self.control_center.duplicate_grids(self.grid_instances)

        for grid_instance in self.row_simplified_grid_instances:
            logger.debug('{}'.format(grid_instance))
            logger.debug(
                '{}grid_instance.cells: {}'.format(
                    SPACE, grid_instance.cells))
            for row in grid_instance.get_empty_rows():
                logger.debug('{}deleting empty_row {}...'.format(SPACE, row))
                grid_instance.remove_row(row)

    def update_column_simplified_grid(self):
        logger = logging.getLogger('update_column_simplified_grid')
        logger.setLevel(logging.INFO)

        # Initialize column_simplified_grid_instances if necessary
        if not self.column_simplified_grid_instances:
            self.column_simplified_grid_instances = \
                self.control_center.duplicate_grids(self.grid_instances)

        for grid_instance in self.column_simplified_grid_instances:
            logger.debug('{}'.format(grid_instance))
            logger.debug(
                '{}grid_instance.cells: {}'.format(SPACE, grid_instance.cells))
            for column in grid_instance.get_empty_columns():
                logger.debug(
                    '{}deleting empty_column {}...'.format(SPACE, column))
                grid_instance.remove_column(column)

    def update_row_column_simplified_grid(self):
        logger = logging.getLogger('update_row_column_simplified_grid')
        logger.setLevel(logging.INFO)

        # Initialize row_column_simplified_grid_instances if necessary
        if not self.row_column_simplified_grid_instances:
            self.row_column_simplified_grid_instances = \
                self.control_center.duplicate_grids(self.grid_instances)

        for grid_instance in self.row_column_simplified_grid_instances:
            logger.debug('{}'.format(grid_instance))
            logger.debug(
                '{}grid_instance.cells: {}'.format(
                    SPACE, grid_instance.cells))
            for row in grid_instance.get_empty_rows():
                logger.debug('{}deleting empty_row {}...'.format(SPACE, row))
                grid_instance.remove_row(row)

            logger.debug(
                '{}grid_instance.cells: {}'.format(SPACE, grid_instance.cells))
            for column in grid_instance.get_empty_columns():
                logger.debug(
                    '{}deleting empty_column {}...'.format(SPACE, column))
                grid_instance.remove_column(column)

    def select_loaded_controllers(self):
        '''
        Selects every controller node that's loaded in the picker graph
        '''
        logger = logging.getLogger('select_loaded_controllers')
        logger.setLevel(logging.INFO)
        for node in self.rect_items.iterkeys():
            node.setSelected(True)
