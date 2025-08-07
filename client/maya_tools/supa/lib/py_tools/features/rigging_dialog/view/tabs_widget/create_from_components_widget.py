"""Create From Components Widget Module."""
from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QLineEdit, QVBoxLayout, QGridLayout,
                            QLabel, QHBoxLayout)

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import warn_symmetry

from smks_core.src.maya.pymel_scene._selection import get_selected_items
from smks_core.src.maya.pymel_scene import select_items
from smks_core.src.qt.widgets.smart_widget import SmartWidget


class CreateFromComponentsWidget(SmartWidget):
    """Create From Loops."""

    add_loop_clicked = Signal()
    remove_loop_clicked = Signal()
    reset_loops_clicked = Signal()
    reselect_loop_clicked = Signal()
    add_up_clicked = Signal()
    remove_up_clicked = Signal()
    reset_ups_clicked = Signal()
    reselect_up_clicked = Signal()
    generate_items_from_loops_clicked = Signal()

    def __init__(self, parent=None):
        """Initialize Constructor."""
        super().__init__(parent=parent)
        main_layout = QVBoxLayout()
        # self.layout().setContentsMargins(0, 0, 0, 0)

        grid_layout = QGridLayout()

        self.loops_selection_line = QLineEdit('', parent=self)
        self.ups_selection_line = QLineEdit('', parent=self)
        self.reselect_loop_line = QLineEdit('', parent=self)
        self.reselect_up_line = QLineEdit('', parent=self)

        add = 'add'
        remove = 'remove'
        reset = 'reset'
        reselect = 'reselect'

        row_0 = [QLabel('Loop'),
                 self.get_button(add, self.add_loop_clicked),
                 self.loops_selection_line,
                 self.get_button(remove, self.remove_loop_clicked),
                 self.get_button(reset, self.reset_loops_clicked),
                 self.reselect_loop_line,
                 self.get_button(reselect, self.reselect_loop_clicked)]
        row_1 = [QLabel('Up'),
                 self.get_button(add, self.add_up_clicked),
                 self.ups_selection_line,
                 self.get_button(remove, self.remove_up_clicked),
                 self.get_button(reset, self.reset_ups_clicked),
                 self.reselect_up_line,
                 self.get_button(reselect, self.reselect_up_clicked)]
        for row, widgets in enumerate([row_0, row_1]):
            for col, widget in enumerate(widgets):
                grid_layout.addWidget(widget, row, col)
                if isinstance(widget, QLineEdit):
                    widget.setEnabled(False)  # Disable QLineEdit instances

        # Option check boxes
        options_layout = QHBoxLayout()

        # Create Placed Items button ------------------------------------------
        loops = 'loops'
        generate_items_from_loops_button = self.get_button(
                loops, self.generate_items_from_loops_clicked)
        generate_items_from_loops_button.setToolTip('Create items at center '
                                                    'of selected component '
                                                    'loops')

        main_layout.addLayout(grid_layout)
        main_layout.addLayout(options_layout)
        main_layout.addWidget(generate_items_from_loops_button)
        main_layout.addStretch()

        self.setLayout(main_layout)

    # region Public Methods
    def set_loop_length(self, length: int):
        self.loops_selection_line.setText(str(length))

    def set_up_length(self, length: int):
        self.ups_selection_line.setText(str(length))

    def set_loop_select_index(self, index):
        self.reselect_loop_line.setText(str(index))

    def set_up_select_index(self, index):
        self.reselect_up_line.setText(str(index))
    # endregion

    # region Private Methods
    # def _set_mirror_plane(self, index):
    #     self.mirror_plane_index = index
    #     LOGGER.debug(f'self.mirror_plane_index: {self.mirror_plane_index}')
    #     axis_vec = self.mirror_plane_combo_box.get_axis_vec()
    #     LOGGER.info(f'mirror_plane axis_vec: {axis_vec}')
    #     self.mirror_plane = axis_vec
    #     LOGGER.debug(f'self.mirror_plane: {self.mirror_plane}')
    #
    # def _initialize(self):
    #     # self.show_local_axis_cb.setChecked(self.show_local_axis)
    #     self.reselect_loop_idx = 0
    #     self.reselect_up_idx = 0
    #
    #     self._update_loops()
    #     self._update_reselect_loop_line()
    #
    #     self._update_ups()
    #     self._update_reselect_up_line()
    #
    # # Center Selection
    # def _update_loops(self):
    #     LOGGER.debug(f'self.loops_selection_line: {self.loops_selection_line}')
    #     self.loops_selection_line.setText(str(len(self.center_selection_seq)))
    #
    # @warn_symmetry
    # def _add_loop_selection(self):
    #     """
    #     Add a new selection group.
    #
    #     Which center will be the center of the created items.
    #     """
    #     self.center_selection_seq.append(self.selected_items)
    #     self._update_loops()

    # def _update_reselect_loop_line(self):
    #     self.reselect_loop_line.setText(str(self.reselect_loop_idx + 1))
    #
    # def _reselect_loop_selection(self):
    #     """Reselect each loop selection group from the stored selections."""
    #     i = self.reselect_loop_idx
    #     select_items(self.center_selection_seq[i])
    #     self._update_reselect_loop_line()
    #     if i < len(self.center_selection_seq) - 1:
    #         self.reselect_loop_idx += 1
    #     else:
    #         self.reselect_loop_idx = 0
    #
    # def _remove_last_loop_selection(self):
    #     """Remove last selection group from the stored selections."""
    #     del self.center_selection_seq[-1]
    #     self._update_loops()
    #
    # def _reset_loop_selection(self):
    #     """Reset all previously made selections."""
    #     self.center_selection_seq = []
    #     self._update_loops()
    #
    # # Up Selection
    # def _update_ups(self):
    #     LOGGER.debug(f'self.ups_selection_line: {self.ups_selection_line}')
    #     self.ups_selection_line.setText(str(len(self.ups_selection_seq)))
    #
    # @warn_symmetry
    # def _add_up_selection(self):
    #     """
    #     Add a new selection group which center will be the up of the
    #     created items.
    #     """
    #     selected_items = get_selected_items()
    #     LOGGER.debug(selected_items)
    #     self.ups_selection_seq.append(selected_items)
    #     self._update_ups()
    #
    # def _update_reselect_up_line(self):
    #     self.reselect_up_line.setText(str(self.reselect_up_idx + 1))
    #
    # def _reselect_up_selection(self):
    #     """Reselect each up selection group from the stored selections."""
    #     i = self.reselect_up_idx
    #     select_items(self.ups_selection_seq[i])
    #     self._update_reselect_up_line()
    #     if i < len(self.ups_selection_seq) - 1:
    #         self.reselect_up_idx += 1
    #     else:
    #         self.reselect_up_idx = 0
