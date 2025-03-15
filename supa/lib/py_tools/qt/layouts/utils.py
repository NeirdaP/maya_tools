import functools

from qtpy.QtWidgets import QGridLayout, QLabel

from smks_core.src.logging import LOGGER


def set_last_column_stretch(layout: QGridLayout, last_column_index: int):
    for col in range(last_column_index + 1):
        stretch = col == last_column_index
        LOGGER.info(f'Setting col: {col} stretch to: {stretch}')
        layout.setColumnStretch(col, stretch)


def no_column_stretch(func):
    """
    Decorator that expected a QGridLayout returning function and adds an
    extra column to it to make it behave like a QHBoxLayout with addStretch.
    """
    @functools.wraps(func)  # Preserves function metadata
    def wrapper(self, attributes):
        layout = func(self, attributes)  # Call the original method

        col = 0
        for col in range(len(attributes)):
            layout.setColumnStretch(col, 0)

        # add a stretchable empty column
        extra_col = col + 1
        layout.addWidget(QLabel(''), 0, extra_col)
        layout.setColumnStretch(extra_col, 1)

        return layout
    return wrapper
