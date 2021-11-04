"""File Ui Podule."""
from smks_core.utils.python import logging_tools
import traceback
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import qt_tools as qtl
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import lib
from smks_core.pipe import path_tools, lib as pipe_lib
from smks_core.utils.maya import files, scene
from smks_core.rigging import facial_tools


class FileDialogModel():
    def __init__(self):
        print('FileDialogModel')
        self.scene_type = 'facial'
        self.import_mode = 'import'
        self.version = 'VALID'
        self.default_file_path = ''
        self.overriding_file_path = ''
        self.override_file_path = False
        self.auto_connect_facial = True
        self.head_controller = 'c_head_anim'
        self.replace = '_{}'.format(pipe_lib.RESULT_PART)
        self.replace_by = ''


class FileDialog(MayaDockableDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'File_Dialog'

    def __init__(self, model_instance, parent=None):
        self.model = model_instance

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()

        super(FileDialog, self).__init__(parent=parent)

        # Qt Layout Content
        self.setLayout(QtWidgets.QVBoxLayout())

        settings_layout = QtWidgets.QHBoxLayout()
        self.layout().addLayout(settings_layout)

        # Import Mode ---------------------------------------------------------
        combo_box_setings = (
            (
                'Scene Type', ('facial', 'mod'),
                self._scene_type_combo_box_activated),
            (
                'Version', ('VALID', 'WORK'),
                self._version_combo_box_activated),
            (
                'Import Mode', ('import', 'reference'),
                self._import_mode_combo_box_activated),
        )
        for label, items, callback in combo_box_setings:
            combo_box_layout = QtWidgets.QVBoxLayout()

            combo_box_label = QtWidgets.QLabel(label)
            combo_box_layout.addWidget(combo_box_label)

            combo_box = QtWidgets.QComboBox()
            for item in items:
                combo_box.addItem(item)
            combo_box.activated[unicode].connect(callback)
            combo_box_layout.addWidget(combo_box)
            settings_layout.addLayout(combo_box_layout)
        # ---------------------------------------------------------------------

        self.file_path_module = qtl.FilePath(self.model)
        self.layout().addWidget(self.file_path_module)

        self.replace_line = QtWidgets.QLineEdit('Replace')
        self.replace_line.setText(self.model.replace)
        self.layout().addWidget(self.replace_line)

        self.replace_by_line = QtWidgets.QLineEdit('By')
        self.replace_by_line.setText(self.model.replace_by)
        self.layout().addWidget(self.replace_by_line)

        buttons_layout = QtWidgets.QHBoxLayout()

        # Import Button -------------------------------------------------------
        import_file_button = QtWidgets.QPushButton('Import File')
        import_file_button.setPalette(qtl.CustomPalette(lib.YELLOW).get())
        import_file_button.clicked.connect(self._import_file_button_clicked)
        buttons_layout.addWidget(import_file_button)
        # ---------------------------------------------------------------------

        # Remove Button -------------------------------------------------------
        remove_file_button = QtWidgets.QPushButton('Remove File')
        remove_file_button.setPalette(qtl.CustomPalette(lib.ORANGE).get())
        remove_file_button.clicked.connect(self._remove_file_button_clicked)
        buttons_layout.addWidget(remove_file_button)
        # ---------------------------------------------------------------------

        self.layout().addLayout(buttons_layout)
        self.layout().addStretch()
        # self.file_path_module.initialize()

    @property
    def replace(self):
        return self.replace_line.text(), self.replace_by_line.text()

    # def _update_replace(self, text):
    #     self.model.replace = text

    # Private methods #########################################################
    def _confirm_namespace_removal(self, namespace):
        self.confirm_dialog = smart_dialogs.ConfirmDialog(
            "Namespace '{}' will be deleted with all of its content.\nDo you "
            "want to continue?".format(namespace))
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            LOGGER.warning('Import cancelled.')
            return False
        return True

    # Callbacks ###############################################################
    # QComboBox.activated callbacks -------------------------------------------
    def _scene_type_combo_box_activated(self, scene_type):
        self.model.scene_type = scene_type
        LOGGER.debug('scene_type: {}'.format(self.model.scene_type))
        self.file_path_module.update_default_file_path_line()

    def _version_combo_box_activated(self, version):
        self.model.version = version
        LOGGER.debug('version: {}'.format(self.model.version))
        self.file_path_module.update_default_file_path_line()

    def _import_mode_combo_box_activated(self, import_mode):
        self.model.import_mode = import_mode
        LOGGER.debug('import_mode: {}'.format(self.model.import_mode))

    # QPushButton.clicked callbacks -------------------------------------------
    def _import_file_button_clicked(self):
        LOGGER.debug('scene_type: {}'.format(self.model.scene_type))
        LOGGER.debug('import_mode: {}'.format(self.model.import_mode))
        LOGGER.debug('version: {}'.format(self.model.version))

        import_file_path = self.file_path_module.get()

        namespace = self.model.scene_type
        if path_tools.check_file(import_file_path):
            if scene.check_namespace(namespace):
                if not self._confirm_namespace_removal(namespace):
                    return False
                scene.delete_namespace(namespace)
            if self.model.import_mode == 'import':
                files.import_file(
                    file_path=import_file_path,
                    namespace=namespace)
                if namespace == 'facial' and self.model.auto_connect_facial:
                    try:
                        LOGGER.debug('self.model.replace: {}'.format(
                            self.model.replace))
                        facial_tools.connect_facial(replace=self.replace)
                        facial_tools.parent_set_members(
                            parent_item=self.model.head_controller)
                        facial_tools.hide_items()
                    except Exception as e:
                        traceback.print_exc()
                        message = (
                            'Import File was not complete:\n\n{}'.format(e))
                        LOGGER.debug('message: {}'.format(message))
                        error_dialog = smart_dialogs.ErrorDialog(message)
                        error_dialog.exec_()

            elif self.model.import_mode == 'reference':
                files.reference_file(
                    file_path=self.file_path_module.get(),
                    namespace=namespace)
            else:
                raise RuntimeError('Unrecognized import mode: {}'.format(
                    self.model.import_mode))
        else:
            LOGGER.debug('import_file_path: {}'.format(import_file_path))
            LOGGER.error('Given file path does not exist')

    def _remove_file_button_clicked(self):
        LOGGER.debug('Removing File...')
        scene.delete_namespace(self.model.scene_type)
