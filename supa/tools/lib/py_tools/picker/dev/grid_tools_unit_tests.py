import logging
from supa.tools.lib.py_tools.picker import grid_tools
reload(grid_tools)


def test_get_empty_rows():
    logger = logging.getLogger('test_remove_row')
    logger.setLevel(logging.DEBUG)
    columns = 30
    rows = 50
    grid_instance = grid_tools.Grid(columns, rows)
    grid_instance.fill_with_empty_cells()

    empty_rows = grid_instance.get_empty_rows()

    logger.debug(
        'Testing len(empty_rows) ({}) and rows ({})...'.format(
            len(empty_rows), rows))

    if len(empty_rows) != grid_instance.rows:
        logger.error(
            'len(empty_rows) ({}) does not match rows ({})!'.format(
                len(empty_rows), rows))
        return False
    logger.debug('Success!')
    return True


def test_remove_row(row_to_remove=5):
    logger = logging.getLogger('test_remove_row')
    logger.setLevel(logging.DEBUG)
    columns = 5
    rows = 10
    grid_instance = grid_tools.Grid(columns, rows)
    grid_instance.fill_with_indexes()
    logger.debug('grid_instance.rows: {}'.format(grid_instance.rows))
    logger.debug('grid_instance.cells: {}'.format(grid_instance.cells))
    grid_instance.remove_row(row_to_remove)
    logger.debug('grid_instance.rows: {}'.format(grid_instance.rows))
    logger.debug('grid_instance.cells: {}'.format(grid_instance.cells))


def test_remove_column():
    logger = logging.getLogger('test_remove_column')
    logger.setLevel(logging.DEBUG)
    columns = 5
    rows = 3
    grid_instance = grid_tools.Grid(columns, rows)
    grid_instance.fill_with_indexes()
    logger.debug('grid_instance.cells: {}'.format(grid_instance.cells))
    grid_instance.remove_column(3)
    logger.debug('grid_instance.cells: {}'.format(grid_instance.cells))


# test_get_empty_rows()
# test_remove_row()
test_remove_column()
