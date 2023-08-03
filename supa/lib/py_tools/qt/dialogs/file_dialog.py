"""File Ui Podule."""
from smks_core.logging import LOGGER
import traceback
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import qt_tools as qtl
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import lib
from supa.lib.py_tools.qt import decorators
from smks_core.pipe import path_tools
from smks_core.pipe import RESULT_PART
from supa.lib.py_tools.features import path_manager
from smks_core.utils.maya import files, scene
from smks_core.rigging.facial import connect


class FileDialogModel():
    def __init__(self):
        LOGGER.debug('FileDialogModel')
        self.scene_type = 'facial'
        self.import_mode = 'import'
        self.version = 'VALID'
        self.default_file_path = ''
        self.overriding_file_path = ''
        self.override_file_path = False
        self.auto_connect_facial = True
        self.head_controller = 'c_head_anim'
        self.replace = '_{}'.format(RESULT_PART)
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
        combo_boxes = []
        for label, items, callback in combo_box_setings:
            combo_box_layout = QtWidgets.QVBoxLayout()

            combo_box_label = QtWidgets.QLabel(label)
            combo_box_layout.addWidget(combo_box_label)

            combo_box = QtWidgets.QComboBox()
            for item in items:
                combo_box.addItem(item)
            combo_box.activated[str].connect(callback)
            combo_box_layout.addWidget(combo_box)
            combo_boxes.append(combo_box)
            settings_layout.addLayout(combo_box_layout)
        self.scene_type_cb = combo_boxes[0]
        self.version_cb = combo_boxes[1]
        self.import_mode_cb = combo_boxes[2]
        # ---------------------------------------------------------------------

        self.file_path_controller = path_manager.TaskPathController()
        self.file_path_controller.set_scene_type(self.scene_type)
        # self.file_path_module.set_input_path()

        self.layout().addWidget(self.file_path_controller.view)

        self.replace_line = QtWidgets.QLineEdit('Replace')
        self.layout().addWidget(self.replace_line)

        self.replace_by_line = QtWidgets.QLineEdit('By')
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
        self._initialize()

    @property
    def head_controller(self):
        return self.model.head_controller

    @property
    def replace(self):
        return self.replace_line.text(), self.replace_by_line.text()

    @property
    def version(self):
        return self.version_cb.currentText()

    @property
    def import_mode(self):
        return self.import_mode_cb.currentText()

    @property
    def scene_type(self):
        return self.scene_type_cb.currentText()

    @property
    def auto_connect_facial(self):
        return True

    # def _update_replace(self, text):
    #     self.model.replace = text

    # Private methods #########################################################
    def _initialize(self):
        self.replace_line.setText(self.model.replace)
        self.replace_by_line.setText(self.model.replace_by)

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
        self.file_path_controller.set_scene_type(scene_type)
        self.model.scene_type = scene_type
        LOGGER.debug('self.scene_type: {}'.format(self.scene_type))
        # self.file_path_module.update_default_file_path_line()
        # self.file_path_controller.set_item(None)

    def _version_combo_box_activated(self, version):
        self.model.version = version
        LOGGER.debug('version: {}'.format(self.version))
        self.file_path_controller.set_version(self.version)
        # self.file_path_module.update_default_file_path_line()
        # self.file_path_controller.set_item(None)

    def _import_mode_combo_box_activated(self, import_mode):
        self.model.import_mode = import_mode
        LOGGER.debug('import_mode: {}'.format(self.import_mode))

    # QPushButton.clicked callbacks -------------------------------------------
    @decorators.notify_user
    def _import_file_button_clicked(self):
        LOGGER.debug('scene_type: {}'.format(self.scene_type))
        LOGGER.debug('import_mode: {}'.format(self.import_mode))
        LOGGER.debug('version: {}'.format(self.version))

        import_file_path = self.file_path_controller.file_path

        namespace = self.scene_type

        report = []
        try:
            if not path_tools.check_file(import_file_path):
                raise RuntimeError('Import path does not exist.')

            if scene.check_namespace(namespace):
                if not self._confirm_namespace_removal(namespace):
                    raise RuntimeError('Namespace removal aborted by user.')
                scene.delete_namespace(namespace)
                report.append('delete_namespace complete.')
            if self.import_mode == 'import':
                try:
                    files.import_file(
                        file_path=import_file_path, namespace=namespace)
                    report.append('import_file complete.')
                except Exception as e:
                    traceback.print_exc()
                    report.append(RuntimeError(
                        'Import File was not complete ({})'.format(str(e))))

                if namespace == 'facial' and self.auto_connect_facial:
                    try:
                        LOGGER.debug('self.replace: {}'.format(
                            self.replace))
                        connect.connect_facial(replace=self.replace)
                        report.append('connect_facial complete.')
                    except Exception as e:
                        traceback.print_exc()
                        report.append(RuntimeError(
                            'Connect Facial was not complete ({})'.format(
                                str(e))))
                    try:
                        connect.parent_set_members(
                            parent_item=self.head_controller)
                    except Exception as e:
                        traceback.print_exc()
                        report.append(RuntimeError(
                            'parent_set_members was not complete ({})'.format(
                                str(e))))
                    try:
                        connect.hide_items()
                    except Exception as e:
                        traceback.print_exc()
                        report.append(RuntimeError(
                            'hide_items was not complete ({})'.format(str(e))))

            elif self.import_mode == 'reference':
                # files.reference_file(
                #     file_path=self.file_path_module.get(), namespace=namespace)
                files.reference_file(
                    file_path=self.file_path_controller.file_path,
                    namespace=namespace)
            else:
                raise RuntimeError('Unrecognized import mode: {}'.format(
                    self.import_mode))

        except Exception as e:
            report.append(e)
        finally:
            self.report_dialog = smart_dialogs.ReportDialog(
                report, title='File Import')
            self.report_dialog.exec_()

    def _remove_file_button_clicked(self):
        LOGGER.debug('Removing File...')
        scene.delete_namespace(self.scene_type)
