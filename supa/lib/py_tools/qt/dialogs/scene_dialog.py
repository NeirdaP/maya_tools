"""Scene Ui Module."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import smart_dialogs
from smks_core.utils.maya import naming, references
from smks_core.utils.maya import shapes, scene, display

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


class SceneDialog(MayaDockableDialog):
    """Scene Ui."""

    ui_name = 'scene_dialog'

    def __init__(self, parent=None):
        """Constructor."""
        super(SceneDialog, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        h_layout = QtWidgets.QHBoxLayout()

        clean_scene_button = sw.ExpandingButton(
            self._clean_scene, sw.SmartIcon('clean'))
        clean_scene_button.setText('')
        clean_scene_button.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        clean_scene_button.setMinimumWidth(100)

        # Side Buttons --------------------------------------------------------
        buttons_layout = QtWidgets.QVBoxLayout()
        self.callbacks = (
            self._delete_unused_nodes,
            self._remove_unkown_plugins,
            self._delete_ghost_shapes,
            self._delete_ref_nodes
        )
        icons_dict = {
            self._delete_unused_nodes: 'unused_node',
            self._remove_unkown_plugins: 'unknown',
            self._delete_ghost_shapes: 'ghost_shape',
            self._delete_ref_nodes: 'reference',
        }
        for callback in self.callbacks:
            icon_name = icons_dict.get(callback)
            button = sw.ExpandingButton(callback, icon=sw.SmartIcon(icon_name))
            buttons_layout.addWidget(button)
        # ---------------------------------------------------------------------

        h_layout.addWidget(clean_scene_button)
        h_layout.addLayout(buttons_layout)

        layout.addLayout(h_layout)

        self.setMinimumWidth(400)
        self.setMinimumHeight(200)

        self.setLayout(layout)
        #######################################################################

    # Private methods #########################################################
    @staticmethod
    def _confirm_and_run(message, callbacks):
        parts = message.split(' ')
        action = parts[0]
        targets = ' '.join(parts[1:])
        LOGGER.debug('callbacks:')
        for callback in callbacks:
            LOGGER.debug('{}- {}'.format(SPACE, callback))
        confirm_dialog = smart_dialogs.ConfirmDialog(
            'The Following actions will be performed:\n\n- {}'
            '\n\nDo you want to continue?'
            .format(message))
        if not confirm_dialog.exec_():
            LOGGER.debug('cleaning cancelled.')
            return False
        for callback in callbacks:
            LOGGER.debug('{}- callback: {}'.format(SPACE, callback))
            amount = callback()
            if amount is not None:
                display.message('{}d {} {}{}'.format(
                    action, amount, targets[:-2], 's' * (amount > 1)))
        return True

    def _get_message(self):
        message = '\n- '.join([c.__doc__ for c in self.callbacks])
        LOGGER.debug('message:')
        LOGGER.debug(message)
        return message

    def _clean_scene(self):
        """Run a complete cleanup of the current scene."""
        self._confirm_and_run(self._get_message(), self.callbacks)

    def _delete_unused_nodes(self):
        """Delete unused nodes."""
        self._confirm_and_run(
            self._delete_unused_nodes.__doc__, [scene.delete_unused_nodes])

    def _remove_unkown_plugins(self):
        """Remove unkown plugins."""
        self._confirm_and_run(
            self._remove_unkown_plugins.__doc__, [scene.wipe_plugins])

    def _delete_ghost_shapes(self):
        """Delete ghost shapes."""
        self._confirm_and_run(
            self._delete_ghost_shapes.__doc__,
            [shapes.delete_items_ghost_shapes])

    def _get_scene_homonyms(self):
        """Get scene homonyms."""
        print naming.get_scene_homonyms()

    def _delete_ref_nodes(self):
        """Delete Reference Nodes."""
        self._confirm_and_run(
            self._delete_ref_nodes.__doc__, [references.delete_ref_nodes])
