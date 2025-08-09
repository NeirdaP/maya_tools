import sys
import math
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya import get_references

from smks_core.src.qt.dialogs.progress_dialog import ProgressDialog

from maya_tools.src.lib.py_tools.features.picker.ctrl_tools import (get_space_info,
                                                                    get_controllers,
                                                                    get_item_color,
                                                                    get_controllers_bbox,
                                                                    get_controllers_groups,
                                                                    get_groups_directions,
                                                                    select_controllers)
from maya_tools.src.lib.py_tools.features.picker.grid_tools import Grid
from maya_tools.src.lib.py_tools.features.picker.model import Model
from maya_tools.src.lib.py_tools.features.picker.view import InputDialog, View


class ControlCenter(object):
    @staticmethod
    def _get_min_length_from_amount(controllers_amount):
        '''
        Returns the smallest possible side length, in order to display
        properly, without any overlay, a given amount of 1 unit square items,
        separated from each others, by a 1 unit spacing.
        Automatically rounds to the next higher square value, in order to make
        sure that the grid is wide enough to hold every controller
        '''
        LOGGER.debug('controllers_amount: {}'.format(controllers_amount))

        # Find the next higher square value (4, 9, 16, 25, 36, etc...)
        while math.sqrt(controllers_amount) % 1:
            controllers_amount += 1
            LOGGER.debug('{}increasing controllers_amount to {}'.format(
                    SPACE, controllers_amount))

        sqrt = math.sqrt(controllers_amount)
        LOGGER.debug('sqrt: {}'.format(sqrt))

        side = sqrt * 2 - 1
        result = int(side)

        LOGGER.debug('result: {}'.format(result))
        return result

    @staticmethod
    def _get_coordinates_dict(controllers, bbox):
        '''
        Returns a dict containing 2D coordinates (dict value) for
        every given controller (dict key)
        '''
        coordinates_dict = {}
        for controller in controllers:
            ws_coordinates = get_space_info([controller])
            LOGGER.debug('{}ws_coordinates: {}'.format(SPACE, ws_coordinates))
            local_coordinates = (
                ws_coordinates[0] - bbox[0], ws_coordinates[1] - bbox[1])
            LOGGER.debug(
                '{}local_coordinates: {}'.format(SPACE, local_coordinates))
            coordinates_dict[controller] = local_coordinates
        return coordinates_dict

    @staticmethod
    def _get_assets():
        """
        Returns: the referenced assets found from the current scene if any.
        """
        return get_references()

    @classmethod
    def _get_grid_size(cls, controllers, bbox):
        min_length = cls._get_min_length_from_amount(len(controllers))

        width = max((bbox[3] - bbox[0]) + 1, min_length)
        height = max((bbox[4] - bbox[1]) + 1, min_length)
        for dimension, label in ((width, 'width'), (height, 'height')):
            if not sys.float_info.min < width < sys.float_info.max:
                LOGGER.error(
                    '{} ({}) is too important! '.format(label, dimension))
                return False
        return width, height

    @classmethod
    def _get_grid_instance(cls, asset, prefix, suffix):
        # Get controllers list
        LOGGER.debug('{}Getting controllers list...'.format(SPACE * 2))
        controllers = get_controllers(asset=asset, prefix=prefix,
                                      suffix=suffix)
        if not controllers:
            raise RuntimeError('No controllers found!')
        LOGGER.debug('Found ({}) controllers'.format(len(controllers)))

        # Get controllers' color dict
        LOGGER.debug(
            "{}Getting controllers' color dict...".format(SPACE * 2))
        color_dict = {}
        for ctrl in controllers:
            color_dict[ctrl] = get_item_color(ctrl)

        # Get controllers' bounding box
        bbox = get_controllers_bbox(controllers)

        # Get grid size (width and height)
        width, height = cls._get_grid_size(controllers, bbox)

        # Get coordinates_dict
        coordinates_dict = cls._get_coordinates_dict(controllers, bbox)

        # Get controllers_groups
        controllers_groups = get_controllers_groups(controllers)

        # Create a grid at bounding box dimensions
        LOGGER.debug(f"{SPACE * 2}Create a grid at bounding box dimensions...")
        grid_instance = Grid(width, height)
        LOGGER.debug('grid_instance: {}'.format(grid_instance))
        grid_instance.controllers = controllers
        grid_instance.color_dict = color_dict
        grid_instance.coordinates_dict = coordinates_dict
        grid_instance.controllers_groups = controllers_groups
        grid_instance.groups_directions = get_groups_directions(
                controllers, controllers_groups)
        grid_instance.fill_with_empty_cells()
        return grid_instance

    @staticmethod
    def select_controllers(controllers_to_select):
        select_controllers(controllers_to_select)
        plural = False
        if len(controllers_to_select) > 1:
            plural = True
        LOGGER.debug(
            "Selected {} controller{}".format(
                len(controllers_to_select), 's' * plural))

    def __init__(self):
        super(ControlCenter, self).__init__()

        self.model = Model()
        self.view = View(control_center=self, model=self.model)

    def assets_combo_box_activated(self, index):
        LOGGER.debug('index: {}'.format(index))
        self.model.selected_asset = self.model.assets[index]

    def update_model_prefix(self, text):

        self.model.prefix = text
        LOGGER.debug('self.model.prefix: {}'.format(self.model.prefix))

    def update_model_suffix(self, text):
        self.model.suffix = text
        LOGGER.debug('self.model.suffix: {}'.format(self.model.suffix))

    def update_assets(self):
        """
        Get every assets found from the current scene and add them to the
        Selectable Assets list"""
        LOGGER.debug('Updating assets...')

        self.view.assets_combo_box.clear()
        self.model.assets = self._get_assets()
        if not self.model.assets:
            LOGGER.warning(
                'No referenced asset could be found in current scene.')
            self.view.assets_combo_box.addItem('None')
            self.view.assets_combo_box.setDisabled(True)
        else:
            LOGGER.debug('self.model.assets:')
            for asset in self.model.assets:
                LOGGER.debug('{}- {}'.format(SPACE, asset))
            self.view.assets_combo_box.addItems(self.model.assets)
            self.view.assets_combo_box.setDisabled(False)

    def load_character_controllers(self):
        '''
        Load all the controllers found for the 'Selected Asset', from given
        'Name Pattern'
        '''
        LOGGER.debug(
            "self.model.selected_asset: {}".format(self.model.selected_asset))

        prefixes = self.model.prefix.split(',')
        LOGGER.debug('prefixes: {}'.format(prefixes))
        grid_instances = []
        placed_controllers = []
        for prefix in prefixes:
            LOGGER.debug("{}prefix: '{}'".format(SPACE, prefix))

            # Get grid_instance
            grid_instance = self._get_grid_instance(
                self.model.selected_asset,
                prefix,
                self.model.suffix)
            LOGGER.debug(
                '{}grid_instance: {}'.format(SPACE * 3, grid_instance))

            # Fill some of the empty grid cells with controllers
            LOGGER.debug(
                "{}Fill the grid with controllers from the controllers_groups"
                "...".format(SPACE * 2))

            plural = False
            if grid_instance.controllers:
                if len(grid_instance.controllers) > 1:
                    plural = True
            plural = 's' * plural
            progress_dialog = ProgressDialog(
                    f'Placing {len(grid_instance.controllers)} '
                    f'Controller{plural}...')

            def progress_callback(
                    progress=None, maximum=None, label_text=None, query=None):
                if query:
                    LOGGER.debug("querying '{}'...".format(query))
                    if query == 'progress':
                        queried_value = progress_dialog.value()
                    elif query == 'maximum':
                        queried_value = progress_dialog.maximum()
                    else:
                        raise RuntimeError(
                            'Non-valid query {}.'.format(query))
                    LOGGER.debug(
                        "Found: '{}'...".format(queried_value))
                    return queried_value
                else:
                    if maximum:
                        LOGGER.debug('setting maximum...')
                        progress_dialog.setMaximum(maximum)
                    if progress:
                        LOGGER.debug(
                            'setting progress value...{}'.format(progress))
                        progress_dialog.setValue(progress)
                    if label_text:
                        LOGGER.debug(
                            'setting label_text value...{}'
                            .format(label_text))
                        progress_dialog.setLabelText(label_text)
            progress_callback(progress=0)
            if not grid_instance.fill_with_controllers(
                    progress_callback=progress_callback):
                LOGGER.error('fill_with_controllers function failed.')
                return False

            # Print the resulting grid
            LOGGER.debug('grid_instance.controllers:')
            for i, controller in enumerate(grid_instance.controllers):
                LOGGER.debug('{}- [{}] {}'.format(SPACE, i, controller))
            LOGGER.debug(
                'Placed {} controllers from pattern {}*{}'.format(
                    len(grid_instance.controllers), prefix, self.model.suffix))
            placed_controllers.extend(grid_instance.controllers)

            # Draw the grid
            # grid_instance.print_grid()
            if grid_instances:
                grid_instance.offset = (1, 0)
            grid_instances.append(grid_instance)

        LOGGER.debug(
            'Placed a total of {} controllers'.format(len(placed_controllers)))

        # Draw Controllers in the graph
        self.view.graph.draw_controllers(
            grid_instances=grid_instances,
            ignore_empty_rows=self.model.simplify_rows,
            ignore_empty_columns=self.model.simplify_columns)

        self.view.landmarks_checkbox.setChecked(False)

    def reset_name_pattern(self):
        '''
        Click to Reset Name Pattern back to default pattern: '?_*_anim'
        '''
        self.view.prefix_line.setText(
            self.model.SETTINGS.get('default_prefix'))
        self.view.suffix_line.setText(
            self.model.SETTINGS.get('default_suffix'))

    def select_all_controllers_button_clicked(self):
        '''
        Select every controller from the selected asset
        '''

        selected_asset = ''
        if self.model.selected_asset:
            selected_asset = self.model.selected_asset
        selected_items = select_controllers('{}:*_anim'.format(selected_asset))
        plural = False
        if len(selected_items) > 1:
            plural = True
        LOGGER.debug(
            "{} controller{} selected".format(
                len(selected_items), 's' * plural))

    def select_anim_curves_button_clicked(self):
        '''
        Select all the animation curves from current scene
        '''
        LOGGER.warning('Not implemented yet')

    def reset_selected_button_clicked(self):
        '''
        Resets the Translate, Rotate and Scale attributes of the selected items
        '''
        LOGGER.warning('Not implemented yet')

    def get_custom_grid_size(self):
        width_dialog = InputDialog(label='Please enter Width value', text='10',
                                   parent=self)
        if width_dialog.exec_():
            width = width_dialog.textValue()

        height_dialog = InputDialog(label='Please enter Height value',
                                    text='10', parent=self)
        if height_dialog.exec_():
            height = height_dialog.textValue()

        return int(width), int(height)

    def get_custom_grid_color(self):
        color_dialog = InputDialog(label='Please enter Color name',
                                   text=str(self.model.SETTINGS.get(
                                           'default_color')),
                                   parent=self)
        if color_dialog.exec_():
            return list(color_dialog.textValue())

    def duplicate_grid(self, grid_instance):
        new_grid_instance = Grid(grid_instance.columns, grid_instance.rows)

        new_grid_instance.__dict__ = dict(grid_instance.__dict__)
        return new_grid_instance

    def duplicate_grids(self, grid_instances):
        new_grid_instances = []
        for grid_instance in grid_instances:
            new_grid_instances.append(self.duplicate_grid(grid_instance))
        return new_grid_instances

    def load_custom_grid(self):
        width, height = self.get_custom_grid_size()
        # color = self.get_custom_grid_color()

        grid_instance = Grid(width, height)
        custom_range = list(range(width * height))
        grid_instance.cells = custom_range
        grid_instance.controllers = [str(i) for i in custom_range]
        grid_instance.controllers_groups = [[i] for i in custom_range]
        grid_instance.color_dict = {}

        self.view.graph.draw_controllers(
            grid_instances=[grid_instance],
            ignore_empty_rows=self.model.simplify_rows,
            ignore_empty_columns=self.model.simplify_columns)

    def empty_selected_cells(self):
        selected_items = self.view.graph.scene().selectedItems()
        LOGGER.debug(
            'selected_items ({}): {}'.format(
                len(selected_items), selected_items))

        grid_instances = []
        for item in selected_items:
            controller = self.view.graph.rect_items.get(item)

            # self.view.graph.scene().removeItem(item)
            grid_instance = self.view.graph.grid_items.get(item)
            if grid_instance not in grid_instances:
                grid_instances.append(grid_instance)

            # empty corresponding cell
            # index = int(controller)
            index = grid_instance.picker.index(controller)
            LOGGER.debug(
                'Setting grid_instance.cells[{}] value to -1'.format(index))
            grid_instance.cells[index] = -1

        LOGGER.debug(
            'identified {} grid_instances from selected_items: {}'.format(
                len(grid_instances), grid_instances))
        self.view.graph.draw_controllers(
            ignore_empty_rows=self.model.simplify_rows,
            ignore_empty_columns=self.model.simplify_columns)

    # def print_empty_rows(self):
    #     for grid_instance in self.view.graph.grid_instances:
    #         LOGGER.debug('{}'.format(grid_instance))
    #         LOGGER.debug('{}empty_rows:'.format(SPACE))
    #         for row in grid_instance.get_empty_rows():
    #             LOGGER.debug('{}- {}'.format(SPACE * 2, row))

    # def print_empty_columns(self):
    #     for grid_instance in self.view.graph.grid_instances:
    #         LOGGER.debug('{}'.format(grid_instance))
    #         LOGGER.debug('{}empty_columns:'.format(SPACE))
    #         for column in grid_instance.get_empty_columns():
    #             LOGGER.debug('{}- {}'.format(SPACE * 2, column))

    # def delete_empty_rows(self):
    #     for grid_instance in self.view.graph.grid_instances:
    #         LOGGER.debug('{}'.format(grid_instance))
    #         LOGGER.debug(
    #             '{}grid_instance.cells: {}'.format(SPACE, grid_instance.cells))
    #         for row in grid_instance.get_empty_rows():
    #             LOGGER.debug('{}deleting empty_row {}...'.format(SPACE, row))
    #             grid_instance.remove_row(row)
    #     self.view.graph.draw_controllers(
    #         ignore_empty_rows=self.model.simplify_rows,
    #         ignore_empty_columns=self.model.simplify_columns)

    # def delete_empty_columns(self):
    #     for grid_instance in self.view.graph.grid_instances:
    #         LOGGER.debug('{}'.format(grid_instance))
    #         LOGGER.debug(
    #             '{}grid_instance.cells: {}'.format(SPACE, grid_instance.cells))
    #         for column in grid_instance.get_empty_columns():
    #             LOGGER.debug(
    #                 '{}deleting empty_column {}...'.format(SPACE, column))
    #             grid_instance.remove_column(column)
    #     self.view.graph.draw_controllers(
    #         ignore_empty_rows=self.model.simplify_rows,
    #         ignore_empty_columns=self.model.simplify_columns)

    def display_landmarks(self, state):
        LOGGER.debug('landmark_items:')
        if not self.view.graph.landmark_items:
            self.view.graph.draw_landmarks()
        for item in self.view.graph.landmark_items:
            LOGGER.debug('{}- {}'.format(SPACE, item))
            item.setVisible(state)

    def update_grid_display(self):
        self.view.graph.draw_controllers(
            ignore_empty_rows=self.model.simplify_rows,
            ignore_empty_columns=self.model.simplify_columns)

    def ignore_empty_rows(self, state):
        self.model.simplify_rows = state
        self.update_grid_display()

    def ignore_empty_columns(self, state):
        self.model.simplify_columns = state
        self.update_grid_display()

    def launch_ui(self):
        self.view.show()
        self.view.initialize()
        self.update_assets()
