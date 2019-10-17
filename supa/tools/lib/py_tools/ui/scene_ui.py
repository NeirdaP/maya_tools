"""Scene Ui Module."""
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from supa.tools.lib.py_tools.qt import dialogs, dockable_ui
from supa.tools.lib.py_tools.maya import shapes, scene
from supa.tools.lib.py_tools.maya import name

# reload(sw)
# reload(dockable_ui)
# reload(dialogs)
# reload(shapes)
# reload(name)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class SceneUi(dockable_ui.DockableUi):
    """Scene Ui."""

    ui_name = 'scene_ui'

    def __init__(self, parent=None):
        """Constructor."""
        super(SceneUi, self).__init__(parent=parent)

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
        )
        icons_dict = {
            self._delete_unused_nodes: 'unused_node',
            self._remove_unkown_plugins: 'unknown',
            self._delete_ghost_shapes: 'ghost',
        }
        for callback in self.callbacks:
            icon_name = icons_dict.get(callback)
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            # button.setAlignment(QtCore.Qt.AlignLeft)
            buttons_layout.addWidget(button)
        # ---------------------------------------------------------------------

        h_layout.addWidget(clean_scene_button)
        h_layout.addLayout(buttons_layout)

        layout.addLayout(h_layout)

        self.setLayout(layout)
        ########################################################################

    # Private methods #########################################################
    @staticmethod
    def _confirm_and_run(message, callbacks):
        LOGGER.debug('callbacks:')
        for callback in callbacks:
            LOGGER.debug('{}- {}'.format(SPACE, callback))
        confirm_dialog = dialogs.ConfirmDialog(
            'Current scene will be cleaned from:\n- {}\nDo you want to continue?'
            .format(message))
        if not confirm_dialog.exec_():
            LOGGER.info('cleaning cancelled.')
            return False
        for callback in callbacks:
            callback()
        return True

    def _clean_scene(self):
        """Run a complete cleanup of the current scene."""
        message = '\n- '.join([
            self._delete_unused_nodes.__doc__,
            self._remove_unkown_plugins.__doc__,
            self._delete_ghost_shapes.__doc__,
        ])
        print message
        self._confirm_and_run(message, self.callbacks)

    def _delete_unused_nodes(self):
        """Delete unused nodes."""
        self._confirm_and_run(
            self._delete_unused_nodes.__doc__, [scene.delete_unused_nodes])

    def _remove_unkown_plugins(self):
        """Remove unkown plugins."""
        message = ()
        self._confirm_and_run(
            self._remove_unkown_plugins.__doc__, [scene.wipe_plugins])

    def _delete_ghost_shapes(self):
        """Delete ghost shapes."""
        self._confirm_and_run(
            self._delete_ghost_shapes.__doc__,
            [shapes.get_items_ghost_shapes])

    def _get_scene_homonyms(self):
        """Get scene homonyms."""
        print name.get_scene_homonyms()
