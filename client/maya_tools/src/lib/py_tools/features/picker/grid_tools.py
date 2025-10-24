from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER


class Grid(object):
    def __init__(self, columns, rows):
        super(Grid, self).__init__()
        self.columns = int(columns)
        self.rows = int(rows)
        self.cells = []
        self.offset = (0, 0)
        self.controllers = []
        self.controllers_groups = []
        self.groups_directions = []
        self.color_dict = {}
        self.coordinates_dict = {}

    def width(self):
        return self.columns

    def height(self):
        return self.rows

    def fill_with_empty_cells(self):
        LOGGER.debug('self.rows: {}'.format(self.rows))
        LOGGER.debug('self.columns: {}'.format(self.columns))
        self.cells = [-1] * self.rows * self.columns
        return self.cells

    def fill_with_indexes(self):
        self.cells = list(range(self.rows * self.columns))
        return self.cells

    def get_empty_rows(self):
        empty_rows = []
        for row in range(self.rows):
            LOGGER.debug('row: {}'.format(row))
            empty = True
            for column in range(self.columns):
                LOGGER.debug('{}column: {}'.format(SPACE, column))
                index = self.get_index((column, row))
                LOGGER.debug('{}index: {}'.format(SPACE * 2, index))
                if self.cells[index] != -1:
                    empty = False
            if empty:
                empty_rows.append(row)

        LOGGER.debug('empty_rows:')
        for row in empty_rows:
            LOGGER.debug('{}- {}'.format(SPACE, row))

        return empty_rows[::-1]

    def get_empty_columns(self):
        empty_columns = []
        for column in range(self.columns):
            LOGGER.debug('column: {}'.format(column))
            empty = True
            for row in range(self.rows):
                LOGGER.debug('{}row: {}'.format(SPACE, row))
                index = self.get_index((column, row))
                LOGGER.debug('{}index: {}'.format(SPACE * 2, index))
                if self.cells[index] != -1:
                    empty = False
            if empty:
                empty_columns.append(column)

        LOGGER.debug('empty_columns:')
        for column in empty_columns:
            LOGGER.debug('{}- {}'.format(SPACE, column))

        return empty_columns[::-1]

    def remove_row(self, row_index):
        if row_index not in list(range(self.rows)):
            LOGGER.error(
                'row_index {} is out of range ({})'.format(
                    row_index, self.rows))
            return False
        LOGGER.debug('Removing row number {}...'.format(row_index))

        start_coordinate = (0, row_index)
        end_coordinate = (self.columns, row_index)
        LOGGER.debug('{}start_coordinate: {}'.format(SPACE, start_coordinate))
        LOGGER.debug('{}end_coordinate: {}'.format(SPACE, end_coordinate))

        start_index = self.get_index(start_coordinate)
        end_index = self.get_index(end_coordinate)
        LOGGER.debug('{}start_index: {}'.format(SPACE, start_index))
        LOGGER.debug('{}end_index: {}'.format(SPACE, end_index))

        new_cells = self.cells[:start_index] + self.cells[end_index:]
        LOGGER.debug('{}len(self.cells): {}'.format(SPACE, len(self.cells)))

        LOGGER.debug('{}len(new_cells): {}'.format(SPACE, len(new_cells)))

        # Decrease the amount of rows by 1
        if not len(new_cells) < len(self.cells):
            LOGGER.warning('No cell was removed from self.cells!')
            return False

        self.rows -= 1
        self.cells = list(new_cells)
        return True

    def remove_column(self, column_index):
        if column_index not in list(range(self.columns)):
            LOGGER.error(
                'column_index {} is out of range ({})'.format(
                    column_index, self.columns))
            return False
        LOGGER.debug('Removing column number {}...'.format(column_index))

        dying_cells = []
        for j in range(self.rows):
            cell_index = self.get_index((column_index, j))
            LOGGER.debug('{}cell_index: {}'.format(SPACE, cell_index))
            dying_cells.append(cell_index)

        new_cells = list(self.cells)
        for cell in dying_cells[::-1]:
            LOGGER.debug('{}deleting cell: {}...'.format(SPACE, cell))
            del new_cells[cell]
            LOGGER.debug(
                '{}len(new_cells): {}'.format(SPACE * 2, len(new_cells)))

        if not len(new_cells) < len(self.cells):
            LOGGER.warning('No cell was removed from self.cells!')
            return False

        self.columns -= 1
        self.cells = list(new_cells)
        return True

    def create_full(self):
        self.cells = []
        i = 0
        for row in range(self.rows):
            for column in range(self.columns):
                self.cells.append(i)
                i += 1
        return self.cells

    def get_index(self, coordinates):
        LOGGER.debug('coordinates: {}'.format(coordinates))
        LOGGER.debug('self.columns: {}'.format(self.columns))
        return coordinates[0] + self.columns * coordinates[1]

    def get_coordinates(self, index):
        LOGGER.debug('self.columns: {}'.format(self.columns))
        return (index % self.columns, index / self.columns)

    def get_neighbour_cell(self, index, direction):
        i, j = self.get_coordinates(index)
        dir_i, dir_j = direction
        coordinates = (i + (1 * dir_i), j + (1 * dir_j))
        return self.get_index(coordinates)

    def get_surrounding_cells(self, index):
        LOGGER.debug('start index: {}'.format(index))

        i, j = self.get_coordinates(index)
        LOGGER.debug('{}start_coordinates: {}'.format(SPACE, (i, j)))

        values = (-1, 1)

        i_range = list(range(self.width()))
        j_range = list(range(self.height()))

        # Get i Neighbours
        i_neighbours = []
        for j_offset in (-1, 0, 1):
            new_j = j + j_offset
            LOGGER.debug('{}new_j: {}'.format(SPACE * 2, new_j))
            for new_i in values:
                LOGGER.debug('{}new_i: {}'.format(SPACE * 3, new_i))
                new_coordinates = (i + new_i, new_j)
                LOGGER.debug(
                    '{}new_coordinates: {}'.format(SPACE * 4, new_coordinates))
                i_neighbours.append(new_coordinates)

        # Get j neighbours
        j_neighbours = []
        for new_j in values:
            LOGGER.debug('{}new_j: {}'.format(SPACE * 2, new_j))
            new_coordinates = (i, j + new_j)
            LOGGER.debug(
                '{}new_coordinates: {}'.format(SPACE * 3, new_coordinates))
            j_neighbours.append(new_coordinates)

        surrounding_cells = []
        LOGGER.debug(
            'Filtering coordinates that are within range ({}, {})'.format(
                i_range, j_range))
        for coordinates in i_neighbours + j_neighbours:
            LOGGER.debug('{}- {}'.format(SPACE, coordinates))
            if coordinates[0] in i_range and coordinates[1] in j_range:
                new_cell_index = self.get_index(coordinates)
                LOGGER.debug(
                    '{}new_cell_index: {}'.format(SPACE * 2, new_cell_index))
                surrounding_cells.append(new_cell_index)

        LOGGER.debug('surrounding_cells:')
        for surrounding_cell in surrounding_cells:
            LOGGER.debug('{}- {}'.format(SPACE, surrounding_cell))

        return surrounding_cells

    def available_for_controller(self, index):
        grid_range = list(range(len(self.cells)))

        LOGGER.debug('checking cell index {}'.format(index))
        length = len(self.cells)
        if index not in list(range(length)):
            LOGGER.debug(
                "Cell {} is not available for controller because it's out of "
                "range [0:{}]".format(index, length))
            return False

        if self.cells[index] != -1:
            LOGGER.debug(
                'Cell {} is not available for controller because it '
                'contains {}'.format(index, self.cells[index]))
            return False
        LOGGER.debug(
            '{}cell {} is available! (contains {})'
            .format(SPACE, index, self.cells[index]))

        LOGGER.debug('Checking surrounding cells...'.format(SPACE))
        surrounding_cells = self.get_surrounding_cells(index)
        LOGGER.debug(
            '{}surrounding cells ({}): {}'
            .format(SPACE, len(surrounding_cells), surrounding_cells))
        for surrounding_cell in surrounding_cells:
            LOGGER.debug(
                '{}surrounding_cell: {} {}'.format(
                    SPACE * 2, surrounding_cell, self.get_coordinates(
                        surrounding_cell)))

            # Check Range validity
            valid_range = True
            if not 0 <= surrounding_cell < length:
                LOGGER.debug(
                    '{}surrounding_cell index ({}) is out of range (0:{})...'
                    .format(SPACE * 3, surrounding_cell, len(grid_range) - 1))
                valid_range = False

            # Check margin avalaibility
            avalaible_for_margin = True
            if not self.available_for_margin(surrounding_cell):
                LOGGER.debug(
                    'Cell {} is not available for margin because '
                    'surrounding_cell {} contains {}'
                    .format(
                        index,
                        surrounding_cell,
                        self.cells[surrounding_cell]))
                avalaible_for_margin = False

            if valid_range and avalaible_for_margin:
                LOGGER.debug(
                    '{}available! (contains {})'
                    .format(SPACE * 4, self.cells[surrounding_cell]))
                self.cells[surrounding_cell] = -2

        LOGGER.debug('Cell {} is available for controller!'.format(index))

        return True

    def available_for_margin(self, index):
        if self.cells[index] > -1:
            LOGGER.warning(
                'Cell {} is not available for margin'.format(index))
            return False
        else:
            return True

    # def get_perpendicular_direction(self, direction):
    #     i, j = direction
    #     return (1 - abs(i), 1 - abs(j))

    # def get_opposite_direction(self, direction):
    #     i, j = direction
    #     return (-1 * i, -1 * j)

    def get_search_offset(self, direction, offset, spiral_mode):
        X = self.rows
        Y = self.columns

        LOGGER.debug('input offset: {}'.format(offset))
        LOGGER.debug('input direction: {}'.format(direction))

        LOGGER.debug('Calculating new offset...')
        # Unpack inputs
        dx, dy = direction

        x_offset, y_offset = offset

        if (-X / 2 < x_offset <= X / 2) and (-Y / 2 < y_offset <= Y / 2):
            LOGGER.debug(
                '{}Case 1 happened: {}, {}'
                .format(SPACE * 4, x_offset, y_offset))

        if x_offset == y_offset \
                or (x_offset < 0 and x_offset == -y_offset) \
                or (x_offset > 0 and x_offset == 1 - y_offset):
            LOGGER.debug(
                '{}Case 2 happened: {}, {}'
                .format(SPACE * 4, x_offset, y_offset))
            if spiral_mode:
                LOGGER.debug(
                    '{}spiral_mode is On, calculating new direction...')
                dx, dy = -dy, dx
        x_offset, y_offset = x_offset + dx, y_offset + dy

        direction = (dx, dy)
        offset = (x_offset, y_offset)

        LOGGER.debug('output direction: {}'.format(direction))
        LOGGER.debug('output offset: {}'.format(offset))
        return (direction, offset)

    def search_free_cell(self, start_index, direction=(0, 0)):
        '''
        Returns the index of the closest cell from start_cell that contains a
        value of -1, using a spiral search algorithm in the grid
        Returns None if no cell index can be found
        '''
        start_coordinates = self.get_coordinates(start_index)
        LOGGER.debug(
            'start_cell: {} {}'.format(start_index, start_coordinates))

        LOGGER.debug('self.columns: {}'.format(self.columns))
        LOGGER.debug('self.rows: {}'.format(self.rows))
        grid_length = len(self.cells)

        # if no direction was given, initiate spiral_mode
        spiral_mode = False
        if direction == (0, 0):
            LOGGER.debug(
                'No direction given -> Setting spiral_mode On and assigning '
                'start direction.'.format(SPACE))
            direction = (0, -1)
            spiral_mode = True
            max_cap = grid_length
        else:
            if direction[0]:
                max_cap = self.columns
            elif direction[1]:
                max_cap = self.rows
        LOGGER.debug('direction: {}'.format(direction))
        LOGGER.debug('max_cap: {}'.format(max_cap))

        offset = (0, 0)
        LOGGER.debug('offset: {}'.format(offset))

        # n_max = range(max(X * 3, Y * 3)**2)
        # LOGGER.debug('n_max: {}'.format(n_max))
        offsets = []
        checked_cells = []
        LOGGER.debug('{}grid_length: {}'.format(SPACE * 2, grid_length))

        grid_range = list(range(grid_length))
        LOGGER.debug('{}grid_range: {}'.format(SPACE * 2, grid_range))

        n = 0
        while len(checked_cells) < grid_length and n < max_cap:
            LOGGER.debug('{}n: {}'.format(SPACE, n))
            LOGGER.debug(
                '{}checked {}/{} cells'.format(
                    SPACE * 2, len(checked_cells), grid_length))
            LOGGER.debug('{}offset: {}'.format(SPACE * 2, offset))
            offsets.append(offset)

            coordinates = (
                start_coordinates[0] + offset[0],
                start_coordinates[1] + offset[1])
            LOGGER.debug(
                '{}new_coordinates (i, j): {}'.format(SPACE * 3, coordinates))

            index = self.get_index(coordinates)
            LOGGER.debug('{}index: {}'.format(SPACE * 4, index))

            if index in checked_cells:
                LOGGER.debug('{}-> Cell already checked.'.format(SPACE * 5))
            else:
                if index not in grid_range:
                    LOGGER.debug('{}-> Out of range.'.format(SPACE * 5))
                else:
                    LOGGER.debug(
                        '{}Check if cell {} is avalaible for controller...'
                        .format(SPACE * 5, index))
                    checked_cells.append(index)

                    available_for_controller = self.available_for_controller(
                        index)
                    if available_for_controller:
                        LOGGER.debug(
                            '{}cell: {} {} is available for controller!'
                            .format(SPACE * 6, index, coordinates))
                        return index

            direction, offset = self.get_search_offset(
                direction, offset, spiral_mode)

            n += 1

        LOGGER.debug('offsets: {}'.format(offsets))
        LOGGER.debug('checked_cells: {}'.format(checked_cells))
        return None

    def spiral_unit_test(rows=5, columns=5):
        LOGGER.debug('{}Creating a grid...'.format(SPACE))
        test_instance = Grid(rows, columns)
        test_instance.create_full()
        grid_size = len(test_instance.grid)
        result_dict = {}
        # for test_cell in range(19, 20):
        for test_cell in range(grid_size):
            LOGGER.debug('{}test_cell: {}'.format(SPACE * 2, test_cell))
            test_instance.grid[test_cell] = -1
            cell_indexes = test_instance.get_surrounding_cells(test_cell)
            for cell in cell_indexes:
                LOGGER.debug('{}cell: {}'.format(SPACE * 3, cell))
                if cell < len(test_instance.grid):
                    test_instance.grid[cell] = -2

            LOGGER.debug(test_instance.grid)
            result_dict[test_cell] = test_instance.spiral_search(0)

        for key, value in result_dict.items():
            LOGGER.debug('{}: {}'.format(key, value))

    def fill_with_controllers(self, progress_callback=None):
        LOGGER.debug('self.columns: {}'.format(self.columns))
        LOGGER.debug('self.rows: {}'.format(self.rows))

        if progress_callback:
            progress_callback(maximum=len(self.controllers))
            progress_callback(progress=0)
            progress_step = 1
            progress = progress_callback(query='progress')

        # Fill the empty grid
        for group_index, group in enumerate(self.controllers_groups):
            LOGGER.debug('group_index: {}'.format(group_index))

            direction = self.groups_directions[group_index]

            for i, controller_index in enumerate(group):
                controller = self.controllers[controller_index]
                LOGGER.debug('\n{}'.format('#' * 80))
                LOGGER.debug(
                    "{}controller: '{}' [{}]".format(
                        SPACE, controller, controller_index))

                if not i:
                    seed_controller = controller
                    LOGGER.debug(
                        '{}seed_controller: {}'.format(SPACE, seed_controller))

                # Get controller 2D coordinates
                coordinates = self.coordinates_dict.get(controller)
                LOGGER.debug(
                    "{}controller's coordinates: {}".format(
                        SPACE * 2, coordinates))

                # Get matching cell in occupation grid
                i, j = coordinates

                # Offset by half of the total bbox' width (self.rows / 2)
                # half_width_offset = int(self.columns) / 2
                i = int(i)
                j = int(j)
                coordinates = i, j

                LOGGER.debug(
                    "{}Cell coordinates: {}".format(SPACE * 2, coordinates))

                grid_cell_index = self.get_index(coordinates)
                LOGGER.debug(
                    '{}grid_cell_index: {}'.format(SPACE * 3, grid_cell_index))

                # Find most appropriate free cell from this coordinates -------
                cell = None
                if direction != (0, 0):
                    # try line search
                    LOGGER.debug(
                        '{}Searching for an available cell, using line_mode'
                        '...'.format(SPACE))
                    LOGGER.debug('{}direction: {}'.format(SPACE, direction))
                    cell = self.search_free_cell(
                        grid_cell_index, direction)
                    LOGGER.debug(
                        '{}Found free cell at index: {}'.format(
                            SPACE * 4, cell))
                    if cell is None:
                        LOGGER.debug(
                            '{}Unable to find any available cell from '
                            'line_mode search.'.format(SPACE))

                if cell is None:
                    # try spiral search
                    LOGGER.debug(
                        '{}Searching for an available cell, using spiral_mode'
                        '...'.format(SPACE))
                    cell = self.search_free_cell(grid_cell_index)

                if cell is None:
                    LOGGER.error('Unable to find any available cell!')
                    continue

                # Update occupation_grid grid_cell_index's content with first
                # controllers' index
                LOGGER.debug(
                    '{}Found an available cell at index: {}'.format(
                        SPACE * 4, cell))
                LOGGER.debug(
                    '{}Updating self.cells[{}] with controller_index:'
                    ' {}...'.format(
                        SPACE * 4, cell, controller_index))
                self.cells[cell] = controller_index

                if progress_callback:
                    progress += progress_step
                    progress_callback(progress=progress)

        return True

    def simplify_grid(self):
        empty_rows = self.get_empty_rows()
        if not empty_rows:
            LOGGER.debug('No empty row to remove.')
            return False

        LOGGER.debug('Removing {} empty rows:'.format(len(empty_rows)))
        for row in empty_rows:
            LOGGER.debug('{}- {}...'.format(SPACE, row))
            self.remove_row(row)

        empty_rows_left = self.get_empty_rows()
        delta = len(empty_rows) - len(empty_rows_left)
        LOGGER.debug(
            'Successfully removed {}/{} empty row!'.format(
                delta, len(empty_rows)))

    def print_grid(self):
        LOGGER.debug('self.cells: {}'.format(self.cells))

        # Print the grid
        string_grid = '|'
        for i, cell in enumerate(self.cells):
            if i and not i % self.columns:
                string_grid += '\n|'
            cell_print = ''
            if cell in (-1, -2):
                cell_print += '.' * 4
            else:
                str_cell = str(cell)
                cell_print = (
                    '{}{}'.format(
                        (4 - len(str_cell)) * '.',
                        str_cell))
            string_grid += ('{}|'.format(cell_print))

        LOGGER.debug('string_grid:\n{}'.format(string_grid))
