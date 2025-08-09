from smks_core.src.logging.singletons import LOGGER
from maya_tools.supa.lib.picker import grid_tools
reload(grid_tools)


def test_get_empty_rows():
    columns = 30
    rows = 50
    grid_instance = grid_tools.Grid(columns, rows)
    grid_instance.fill_with_empty_cells()

    empty_rows = grid_instance.get_empty_rows()

    LOGGER.debug(
        'Testing len(empty_rows) ({}) and rows ({})...'.format(
            len(empty_rows), rows))

    if len(empty_rows) != grid_instance.rows:
        LOGGER.error(
            'len(empty_rows) ({}) does not match rows ({})!'.format(
                len(empty_rows), rows))
        return False
    LOGGER.debug('Success!')
    return True


def test_remove_row(row_to_remove=5):
    columns = 5
    rows = 10
    grid_instance = grid_tools.Grid(columns, rows)
    grid_instance.fill_with_indexes()
    LOGGER.debug('grid_instance.rows: {}'.format(grid_instance.rows))
    LOGGER.debug('grid_instance.cells: {}'.format(grid_instance.cells))
    grid_instance.remove_row(row_to_remove)
    LOGGER.debug('grid_instance.rows: {}'.format(grid_instance.rows))
    LOGGER.debug('grid_instance.cells: {}'.format(grid_instance.cells))


def test_remove_column():
    columns = 5
    rows = 3
    grid_instance = grid_tools.Grid(columns, rows)
    grid_instance.fill_with_indexes()
    LOGGER.debug('grid_instance.cells: {}'.format(grid_instance.cells))
    grid_instance.remove_column(3)
    LOGGER.debug('grid_instance.cells: {}'.format(grid_instance.cells))


# test_get_empty_rows()
# test_remove_row()
test_remove_column()
