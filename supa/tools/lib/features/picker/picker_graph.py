import math
import logging
from qtpy import QtCore, QtGui, QtWidgets
from . import model, graph_items

reload(model)
reload(graph_items)

SETTINGS = model.Model.SETTINGS
SPACE = ' ' * 4
LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class PickerGraph(QtWidgets.QGraphicsView):
    @staticmethod
    def _get_controller_color(controllers_dict, controller):
        default_color = SETTINGS.get('default_color')
        logging.debug('default_color: {}'.format(default_color))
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
        logging.debug('{}new_scale: {}'.format(SPACE, new_scale))

    def resizeEvent(self, event):
        logging.debug('event: {}'.format(event))
        transform = self.transform()
        logging.debug('transform: {}'.format(transform))
        bbox = self.scene().itemsBoundingRect()
        logging.debug('bbox: {}'.format(bbox))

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
        logging.debug('controller: {}'.format(controller))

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
        grid_size = SETTINGS.get('grid_size') * self.grid_step

        logging.debug("SETTINGS: {}".format(SETTINGS))

        logging.debug("Grid Step is set to: {}".format(self.grid_step))
        logging.debug("Grid Size is set to: {}".format(grid_size))

        self.landmark_items = []

        # Draw Grid
        grid_range = range(
            self.grid_step, grid_size + self.grid_step, self.grid_step)
        logging.debug("Drawing scene grid...")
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
        logging.debug("Drawing scene landmark...")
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
        # Define margin ratio 5% of the total area square root, by default
        margin_ratio = .05

        # Get View Size
        logging.debug("Get View Size...")
        logging.debug(
            '{}view_size().width(): {}'.format(SPACE, self.size().width()))
        logging.debug(
            '{}view_size().height(): {}'.format(SPACE, self.size().height()))

        # Get Item's boundingRect's width and height
        logging.debug("Get Item's boundingRect's width and height...")
        bbox_width = self.scene().itemsBoundingRect().width()
        bbox_height = self.scene().itemsBoundingRect().height()
        logging.debug('{}bbox_width: {}'.format(SPACE, bbox_width))
        logging.debug('{}bbox_height: {}'.format(SPACE, bbox_height))

        # Get prev scale value (assuming it's homothetic)
        logging.debug("Get previous scale value...")
        prev_scale = self.transform().m11()
        logging.debug('{}prev_scale: {}'.format(SPACE, prev_scale))

        # Calculate scaled bbox's width and height
        logging.debug("Calculate scaled bbox's width and height...")
        scaled_bbox_width = bbox_width * prev_scale
        scaled_bbox_height = bbox_height * prev_scale
        logging.debug(
            '{}bbox_width (scaled by {}): {}'.format(
                SPACE, prev_scale, scaled_bbox_width))
        logging.debug(
            '{}bbox_height (scaled by {}): {}'.format(
                SPACE, prev_scale, scaled_bbox_height))

        # Calculate margin
        logging.debug('Calculate margin...')
        margin = math.sqrt(
            scaled_bbox_width * scaled_bbox_height) * margin_ratio
        logging.debug('{}margin: {}'.format(SPACE, margin))

        # Calculate new scale_factor
        logging.debug('Calculate new scale_factor...')
        wanted_width = scaled_bbox_width + 2 * margin
        wanted_height = scaled_bbox_height + 2 * margin
        width_scale_factor = self.size().width() / wanted_width
        height_scale_factor = self.size().height() / wanted_height
        logging.debug(
            '{}width_scale_factor: {}'.format(SPACE, width_scale_factor))
        logging.debug(
            '{}height_scale_factor): {}'.format(SPACE, height_scale_factor))

        logging.debug('{}Using smaller value as scale_factor...'.format(SPACE))
        scale_factor = min([width_scale_factor, height_scale_factor])
        # scale_factor /= 2
        # scale_factor /= previous_scale
        logging.debug('{}scale_factor: {}'.format(SPACE * 2, scale_factor))

        # Apply scale_factor
        logging.debug('Applying scale_factor...')
        self.scale(scale_factor, scale_factor)

        # Get Item's boundingRect's width and height
        logging.debug("Getting Item's boundingRect's width and height...")
        bbox_width = self.scene().itemsBoundingRect().width()
        bbox_height = self.scene().itemsBoundingRect().height()
        logging.debug('{}bbox_width: {}'.format(SPACE, bbox_width))
        logging.debug('{}bbox_height: {}'.format(SPACE, bbox_height))

        # Get new_scale
        logging.debug("Getting new_scale...")
        new_scale = self.transform().m11()
        logging.debug('{}new_scale: {}'.format(SPACE, new_scale))

        # Calculate scaled bbox's width and height
        logging.debug("Calculating scaled bbox's width and height...")
        scaled_bbox_width = bbox_width * new_scale
        scaled_bbox_height = bbox_height * new_scale
        logging.debug(
            '{}bbox_width (scaled by {}): {}'.format(
                SPACE, new_scale, scaled_bbox_width))
        logging.debug(
            '{}bbox_height (scaled by {}): {}'.format(
                SPACE, new_scale, scaled_bbox_height))

    def initialize(self):
        self.draw_landmarks()
        self.fit_view()

    def get_grid_instances(self, ignore_empty_rows, ignore_empty_columns):
        instances = []
        if ignore_empty_rows and ignore_empty_columns:
            self.update_row_column_simplified_grid()
            instances = self.row_column_simplified_grid_instances
            logging.debug('using row_column_simplified_grid_instances...')
        elif ignore_empty_rows and not ignore_empty_columns:
            self.update_row_simplified_grid()
            instances = self.row_simplified_grid_instances
            logging.debug('using row_simplified_grid_instances...')
        elif ignore_empty_columns and not ignore_empty_rows:
            self.update_column_simplified_grid()
            instances = self.column_simplified_grid_instances
            logging.debug('using column_simplified_grid_instances...')
        else:
            instances = self.grid_instances
            logging.debug('using grid_instances...')

        logging.debug('using instances:')
        for instance in instances:
            logging.debug(
                '{}- {}:{}'.format(SPACE, instance, len(instance.cells)))
        return instances

    def draw_controllers(
            self,
            grid_instances=None,
            ignore_empty_rows=False,
            ignore_empty_columns=False):
        self.scene().clear()
        self.landmark_items = []

        if not grid_instances and not self.grid_instances:
            logging.error('No grid instance to draw.')
            return False

        if grid_instances:
            logging.debug(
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

            logging.debug('grid_instance: {}'.format(grid_instance))
            logging.debug(
                '{}cells ({}): {}'.format(
                    SPACE, grid_instance.cells, len(grid_instance.cells)))
            logging.debug('{}columns: {}'.format(SPACE, grid_instance.columns))
            logging.debug('{}rows: {}'.format(SPACE, grid_instance.rows))
            logging.debug('{}controllers: {}'.format(
                SPACE, grid_instance.controllers))
            logging.debug('{}color_dict: {}'.format(
                SPACE, grid_instance.color_dict))
            logging.debug('{}offset: {}'.format(SPACE, grid_instance.offset))

            grid_offset_x, grid_offset_y = grid_instance.offset
            pixel_offset_x += (
                grid_offset_x * grid_instances[g - 1].columns)
            pixel_offset_y += grid_offset_y * grid_instances[g - 1].rows
            pixel_offset = (pixel_offset_x, pixel_offset_y)
            logging.debug('{}pixel_offset: {}'.format(SPACE * 2, pixel_offset))

            logging.debug(
                "Drawing {}*{} grid ({} cells)...".format(
                    grid_instance.width(),
                    grid_instance.height(),
                    len(grid_instance.cells)))

            for i, cell_index in enumerate(grid_instance.cells):
                if cell_index > -1:
                    logging.debug(
                        '{}controller {}: cell_index: {}'
                        .format(SPACE, i, cell_index))

                    # Get controller name
                    controller = grid_instance.controllers[cell_index]
                    logging.debug(
                        "{}controller name: '{}'".format(
                            SPACE * 2, controller))

                    # Get controller color
                    color = grid_instance.color_dict.get(
                        controller, (128, 128, 128))
                    logging.debug("{}color: '{}'".format(SPACE * 2, color))
                    if color:
                        q_color = QtGui.QColor(*color)

                    # Get Coordinates
                    coordinates = grid_instance.get_coordinates(i)
                    x, y = coordinates
                    logging.debug(
                        "{}coordinates: {}".format(SPACE * 2, coordinates))

                    logging.debug('offsetting coordinates...')
                    new_x = x + pixel_offset_x
                    new_y = -y + pixel_offset_y
                    coordinates = (new_x, new_y)
                    logging.debug(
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
        # Initialize row_simplified_grid_instances if necessary
        if not self.row_simplified_grid_instances:
            self.row_simplified_grid_instances = \
                self.control_center.duplicate_grids(self.grid_instances)

        for grid_instance in self.row_simplified_grid_instances:
            logging.debug('{}'.format(grid_instance))
            logging.debug(
                '{}grid_instance.cells: {}'.format(
                    SPACE, grid_instance.cells))
            for row in grid_instance.get_empty_rows():
                logging.debug('{}deleting empty_row {}...'.format(SPACE, row))
                grid_instance.remove_row(row)

    def update_column_simplified_grid(self):
        # Initialize column_simplified_grid_instances if necessary
        if not self.column_simplified_grid_instances:
            self.column_simplified_grid_instances = \
                self.control_center.duplicate_grids(self.grid_instances)

        for grid_instance in self.column_simplified_grid_instances:
            logging.debug('{}'.format(grid_instance))
            logging.debug(
                '{}grid_instance.cells: {}'.format(SPACE, grid_instance.cells))
            for column in grid_instance.get_empty_columns():
                logging.debug(
                    '{}deleting empty_column {}...'.format(SPACE, column))
                grid_instance.remove_column(column)

    def update_row_column_simplified_grid(self):
        # Initialize row_column_simplified_grid_instances if necessary
        if not self.row_column_simplified_grid_instances:
            self.row_column_simplified_grid_instances = \
                self.control_center.duplicate_grids(self.grid_instances)

        for grid_instance in self.row_column_simplified_grid_instances:
            logging.debug('{}'.format(grid_instance))
            logging.debug(
                '{}grid_instance.cells: {}'.format(
                    SPACE, grid_instance.cells))
            for row in grid_instance.get_empty_rows():
                logging.debug('{}deleting empty_row {}...'.format(SPACE, row))
                grid_instance.remove_row(row)

            logging.debug(
                '{}grid_instance.cells: {}'.format(SPACE, grid_instance.cells))
            for column in grid_instance.get_empty_columns():
                logging.debug(
                    '{}deleting empty_column {}...'.format(SPACE, column))
                grid_instance.remove_column(column)

    def select_loaded_controllers(self):
        '''
        Selects every controller node that's loaded in the picker graph
        '''
        for node in self.rect_items.iterkeys():
            node.setSelected(True)
