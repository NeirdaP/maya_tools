from pathlib import Path

from smks_core.src.logging import LOGGER
from smks_core.src.qt.dialogs.input_dialogs.file_path_input_dialog import (
    FilePathInputDialog)

from supa.lib.py_tools.features.skinning_panel.dialogs.selection_dialog import(
    SelectionDialog)


def _get_creation_mode(selected_items):
    new_dialog = SelectionDialog(len(selected_items))
    user_choice = new_dialog.exec_()
    if not user_choice:
        LOGGER.warning('Aborted by user')
        return False
    else:
        return user_choice


def get_file_path_from_user(pre_filled_file_path) -> Path:
    file_path_dialog = FilePathInputDialog(pre_filled_file_path)
    if file_path_dialog.exec_():
        file_path = file_path_dialog.path
        LOGGER.info(f'file_path: {file_path}')
        return file_path
