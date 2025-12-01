import traceback

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.file_utils import import_file, reference_file
from smks_core.src.maya.core.nodes.attributes.set.pymel import hide_items
from smks_core.src.maya.core.nodes.naming.namespaces import (delete_namespace,
                                                             check_namespace)
from smks_core.src.maya.rigging.facial.connect import (connect_facial,
                                                       parent_set_members)
from smks_core.src.smks_utils.files import check_file
from maya_tools.src.lib.py_tools.features.file_dialog.model import (
    FileDialogModel)
from maya_tools.src.lib.py_tools.features.file_dialog.file_maya_widget import (
    FileMayaWidget)
from maya_tools.src.lib.py_tools.features.path_manager.task_path_controller\
    import TaskPathController
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.qt.dialogs.report_dialog import ReportDialog


class FileDialogController(object):
    def __init__(self, model: FileDialogModel, view: FileMayaWidget):
        super().__init__()
        self._model = model
        self._view = view

        self._task_path_controller = TaskPathController(
                self.model, self.view.file_path_widget)

    # region Properties
    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    @property
    def task_path_controller(self):
        return self._task_path_controller

    @property
    def scene_type(self):
        return self.view.scene_type

    @property
    def version(self):
        return self.view.version

    @property
    def auto_connect_facial(self):
        return True

    @property
    def head_controller(self):
        return self.model.head_controller

    @property
    def replace(self):
        return self.model.replace, self.model.replace_by
    # endregion

    # region Public Methods
    def set_scene_type(self, scene_type):
        self.task_path_controller.set_scene_type(scene_type)
        self.model.scene_type = scene_type

    def set_version(self, version):
        self.model.version = version

    def set_import_mode(self, import_mode):
        self.model.import_mode = import_mode

    def set_replace(self, replace):
        self.model.replace = replace

    def set_replace_by(self, replace_by):
        self.model.replace_by = replace_by

    def remove_file_content(self):
        LOGGER.debug('Removing File...')
        delete_namespace(self.scene_type)

    @show_error_dialog
    def import_file(self):
        import_file_path = self.task_path_controller.file_path
        # namespace = self.model.namespace
        namespace = self.view.scene_type
        import_mode = self.model.import_mode

        LOGGER.debug(f'scene_type: {namespace}')
        LOGGER.debug(f'import_mode: {import_mode}')
        LOGGER.debug(f'version: {self.version}')

        report = []
        try:
            if not check_file(import_file_path):
                raise RuntimeError('Import path does not exist.')

            if check_namespace(namespace):
                if not self._confirm_namespace_removal(namespace):
                    raise RuntimeError('Namespace removal aborted by user.')
                delete_namespace(namespace)
                report.append('delete_namespace complete.')
            if import_mode == 'import':
                try:
                    import_file(file_path=import_file_path,
                            namespace=namespace)
                    report.append('import_file complete.')
                except Exception as e:
                    traceback.print_exc()
                    report.append(RuntimeError(
                            'Import File was not complete ({})'.format(
                                str(e))))

                if namespace == 'facial' and self.auto_connect_facial:
                    try:
                        LOGGER.debug('self.replace: {}'.format(self.replace))
                        connect_facial(replace=self.replace)
                        report.append('connect_facial complete.')
                    except Exception as e:
                        traceback.print_exc()
                        report.append(RuntimeError(
                                'Connect Facial was not complete ({})'.format(
                                        str(e))))
                    try:
                        parent_set_members(parent_item=self.head_controller)
                    except Exception as e:
                        traceback.print_exc()
                        report.append(RuntimeError(
                                'parent_set_members was not complete ({})'.format(
                                        str(e))))
                    try:
                        hide_items()
                    except Exception as e:
                        traceback.print_exc()
                        report.append(RuntimeError(
                                'hide_items was not complete ({})'.format(
                                    str(e))))

            elif self.import_mode == 'reference':
                # files.reference_file(
                #     file_path=self.file_path_module.get(), namespace=namespace)
                reference_file(file_path=self.file_path_controller.file_path,
                        namespace=namespace)
            else:
                raise RuntimeError('Unrecognized import mode: {}'.format(
                        self.import_mode))

        except Exception as e:
            report.append(e)
        finally:
            self.report_dialog = ReportDialog(report, title='File Import')
            self.report_dialog.exec_()

    def run(self):
        self.view.show()
    # endregion

    # region Private Methods
    def _confirm_namespace_removal(self, namespace):
        self.confirm_dialog = RoundedConfirmDialog(
            f"Namespace '{namespace}' will be deleted with all of its "
            f"content.\nDo you want to continue?")
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            LOGGER.warning('Import cancelled.')
            return False
        return True
    # endregion
