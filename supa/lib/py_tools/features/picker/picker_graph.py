import math

from smks_core.src.logging import LOGGER
from qtpy import QtCore, QtGui, QtWidgets

from smks_core.src.maya.selection.cmds import select_controllers
from smks_core.src.python.maths.constants import SIGNS
from . import model, graph_items


SETTINGS = model.Model.SETTINGS


class PickerGraph(QtWidgets.QGraphicsView):
    @staticmethod
    def _get_controller_color(controllers_dict, controller):
        default_color = SETTINGS.get('default_color')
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

    def resizeEvent(self, event):
        transform = self.transform()
        bbox = self.scene().itemsBoundingRect()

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
        controllers_to_select = []
        for item in selected_items:
            controllers_to_select.append(self.rect_items.get(item))
        select_controllers(controllers_to_select)

    def _draw_controller(self, coordinates, controller, q_color):

        new_node = graph_items.ControllerNode(
            coordinates,
            grid_step=self.grid_step,
            label=controller,
            color=q_color)
        self.scene().addItem(new_node)

        if False:
            new_label = graph_items.ControllerLabel(controller)
            self.scene().addItem(new_label)

        return new_node

    def draw_landmarks(self):
        grid_size = SETTINGS.get('grid_size') * self.grid_step

        self.landmark_items = []

        # Draw Grid
        grid_range = list(range(
            self.grid_step, grid_size + self.grid_step, self.grid_step))
        for i in grid_range:
            for axis in [(1, 0), (0, 1)]:
                for direction in SIGNS:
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

        # Get Item's boundingRect's width and height
        bbox_width = self.scene().itemsBoundingRect().width()
        bbox_height = self.scene().itemsBoundingRect().height()

        # Get prev scale value (assuming it's homothetic)
        prev_scale = self.transform().m11()

        # Calculate scaled bbox's width and height
        scaled_bbox_width = bbox_width * prev_scale
        scaled_bbox_height = bbox_height * prev_scale

        # Calculate margin
        margin = math.sqrt(scaled_bbox_width
                           * scaled_bbox_height) * margin_ratio

        # Calculate new scale_factor
        wanted_width = scaled_bbox_width + 2 * margin
        wanted_height = scaled_bbox_height + 2 * margin
        width_scale_factor = self.size().width() / wanted_width
        height_scale_factor = self.size().height() / wanted_height
        scale_factor = min([width_scale_factor, height_scale_factor])
        # scale_factor /= 2
        # scale_factor /= previous_scale

        # Apply scale_factor
        self.scale(scale_factor, scale_factor)

    def initialize(self):
        self.draw_landmarks()
        self.fit_view()

    def get_grid_instances(self, ignore_empty_rows, ignore_empty_columns):
        instances = []
        if ignore_empty_rows and ignore_empty_columns:
            self.update_row_column_simplified_grid()
            instances = self.row_column_simplified_grid_instances
        elif ignore_empty_rows and not ignore_empty_columns:
            self.update_row_simplified_grid()
            instances = self.row_simplified_grid_instances
        elif ignore_empty_columns and not ignore_empty_rows:
            self.update_column_simplified_grid()
            instances = self.column_simplified_grid_instances
        else:
            instances = self.grid_instances

        return instances

    def draw_controllers(self,
                         grid_instances=None,
                         ignore_empty_rows=False,
                         ignore_empty_columns=False):
        self.scene().clear()
        self.landmark_items = []

        if not grid_instances and not self.grid_instances:
            LOGGER.error('No grid instance to draw.')
            return False

        if grid_instances:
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
            grid_offset_x, grid_offset_y = grid_instance.offset
            pixel_offset_x += (grid_offset_x * grid_instances[g - 1].columns)
            pixel_offset_y += grid_offset_y * grid_instances[g - 1].rows
            pixel_offset = (pixel_offset_x, pixel_offset_y)

            for i, cell_index in enumerate(grid_instance.cells):
                if cell_index > -1:

                    # Get controller name
                    controller = grid_instance.controllers[cell_index]

                    # Get controller color
                    color = grid_instance.color_dict.get(controller,
                                                         (128, 128, 128))
                    if color:
                        q_color = QtGui.QColor(*color)

                    # Get Coordinates
                    coordinates = grid_instance.get_coordinates(i)
                    x, y = coordinates

                    new_x = x + pixel_offset_x
                    new_y = -y + pixel_offset_y
                    coordinates = (new_x, new_y)

                    # Draw controller node
                    new_node = self._draw_controller(coordinates, controller,
                                                     q_color)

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
            for row in grid_instance.get_empty_rows():
                grid_instance.remove_row(row)

    def update_column_simplified_grid(self):
        # Initialize column_simplified_grid_instances if necessary
        if not self.column_simplified_grid_instances:
            self.column_simplified_grid_instances = \
                self.control_center.duplicate_grids(self.grid_instances)

        for grid_instance in self.column_simplified_grid_instances:
            for column in grid_instance.get_empty_columns():
                grid_instance.remove_column(column)

    def update_row_column_simplified_grid(self):
        # Initialize row_column_simplified_grid_instances if necessary
        if not self.row_column_simplified_grid_instances:
            self.row_column_simplified_grid_instances = \
                self.control_center.duplicate_grids(self.grid_instances)

        for grid_instance in self.row_column_simplified_grid_instances:
            for row in grid_instance.get_empty_rows():
                grid_instance.remove_row(row)

            for column in grid_instance.get_empty_columns():
                grid_instance.remove_column(column)

    def select_loaded_controllers(self):
        """
        Selects every controller node that's loaded in the picker graph
        :return:
        :rtype:
        """
        for node in self.rect_items.keys():
            node.setSelected(True)
