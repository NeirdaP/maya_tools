from qtpy import QtWidgets
from . import buttons


class DevPanel(QtWidgets.QGroupBox):
    """Edit Panel Class."""

    def __init__(self, controller, *args, **kwargs):
        super(DevPanel, self).__init__('Dev', *args, **kwargs)

        self.controller = controller

        self.setCheckable(True)
        self.setChecked(True)
        layout = QtWidgets.QGridLayout()
        dev_settings = (
            (self._print_char_dict, 'print'),
            (self._print_selected_limbs, 'select'),
            (self._draw_char, 'edit'),
            (self._print_nodes, 'node'),
            (self._apply_default_config, 'none'),
            (self._print_ancestors, 'ancestor'),
        )
        row = 0
        col = 0
        for callback, icon in dev_settings:
            layout.addWidget(buttons.YellowButton(
                callback, icon=icon, label=False), row, col)
            if col < 2:
                col += 1
            else:
                row += 1
                col = 0
        self.setLayout(layout)

    def _print_char_dict(self):
        """Print Character's config Dict"""
        self.controller.print_char_dict()

    def _print_selected_limbs(self):
        """Print the list of selected limbs in the graph."""
        self.controller.print_selected_limbs()

    def _draw_char(self):
        """Force re-drawing the character graph nodes."""
        self.controller.draw_asset()

    def _print_nodes(self):
        """Print the list of all the nodes registered in the graph."""
        self.controller.print_nodes()

    def _apply_default_config(self):
        """Apply default config (root only) to current character."""
        self.controller.apply_default_hierarchy_config()

    def _print_ancestors(self):
        """Print Selected Limb's ancestors."""
        self.controller.print_ancestors()
