import logging
from supa.tools.lib.picker import grid_tools
reload(grid_tools)


def test_get_empty_rows():
    columns = 30
    rows = 50
    grid_instance = grid_tools.Grid(columns, rows)
    grid_instance.fill_with_empty_cells()

    empty_rows = grid_instance.get_empty_rows()

    logging.debug(
        'Testing len(empty_rows) ({}) and rows ({})...'.format(
            len(empty_rows), rows))

    if len(empty_rows) != grid_instance.rows:
        logging.error(
            'len(empty_rows) ({}) does not match rows ({})!'.format(
                len(empty_rows), rows))
        return False
    logging.debug('Success!')
    return True


def test_remove_row(row_to_remove=5):
    columns = 5
    rows = 10
    grid_instance = grid_tools.Grid(columns, rows)
    grid_instance.fill_with_indexes()
    logging.debug('grid_instance.rows: {}'.format(grid_instance.rows))
    logging.debug('grid_instance.cells: {}'.format(grid_instance.cells))
    grid_instance.remove_row(row_to_remove)
    logging.debug('grid_instance.rows: {}'.format(grid_instance.rows))
    logging.debug('grid_instance.cells: {}'.format(grid_instance.cells))


def test_remove_column():
    columns = 5
    rows = 3
    grid_instance = grid_tools.Grid(columns, rows)
    grid_instance.fill_with_indexes()
    logging.debug('grid_instance.cells: {}'.format(grid_instance.cells))
    grid_instance.remove_column(3)
    logging.debug('grid_instance.cells: {}'.format(grid_instance.cells))


# test_get_empty_rows()
# test_remove_row()
test_remove_column()
