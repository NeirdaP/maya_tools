from qtpy.QtCore import Qt
from qtpy.QtGui import QValidator
from qtpy.QtWidgets import QLineEdit, QCompleter

from supa.lib.py_tools.qt.config import HexaColor


class CompleterValidator(QValidator):
    def __init__(self, completer, parent=None):
        super().__init__(parent)
        self.completer = completer

    def validate(self, input_text, pos):
        if input_text in self.completer.model().stringList():
            return self.Acceptable, input_text, pos
        return self.Invalid, input_text, pos


class MissingLineEdit(QLineEdit):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"background-color: {HexaColor.YELLOW}; "
                           f"color: {HexaColor.BLACK}")


class SceneJointsCompleter(QCompleter):
    def __init__(self, scene_joints):
        super().__init__(scene_joints)
        completer = QCompleter(scene_joints)
        completer.setCompletionMode(QCompleter.PopupCompletion)
        # Case-insensitive completion
        completer.setCaseSensitivity(Qt.CaseInsensitive)


class RemapLineEdit(QLineEdit):
    """
    Custom QLineEdit that take a missing influence name, a list of scene
    joints and an optional parent as arguments and can return a mapping_dict
    of the form: {<missing_influence>: <remapped_influence>}
    """
    def __init__(self, missing_influence, scene_joints, parent=None):
        super().__init__('', parent=parent)
        self._missing_influence = missing_influence
        self._scene_joints = scene_joints
        completer = SceneJointsCompleter(scene_joints)
        self.setCompleter(completer)

        # Connect the editingFinished signal to the update_style function
        self.textChanged.connect(self.update_line_edit_style)

    @property
    def scene_joints(self) -> list:
        return self._scene_joints

    @property
    def missing_influence(self) -> str:
        return self._missing_influence

    def update_line_edit_style(self):
        text = self.text()
        scene_joints = self.scene_joints
        if self.text() in scene_joints:
            self.setStyleSheet(f"background-color: {HexaColor.GREEN};"
                               f"color: {HexaColor.BLACK}")
        else:
            self.setStyleSheet("")

    def get_mapping_dict(self) -> dict:
        """
        Return the mapping dict for a single missing influence.
        Returns:
            dict of the form {<missing_influence>: <remapped_influence>}
        """
        return {self.missing_influence: self.text()}
