# from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.smart_dialogs import ConfirmDialog
from supa.lib.py_tools.qt.smart_dialogs import ErrorDialog
from supa.lib.py_tools.qt.input_dialogs.bank import InputDialog


# class Dialog(dialogs.Dialog):
#     def __init__(self, *args, **kwargs):
#         super(Dialog, self).__init__(*args, **kwargs)


class ConfirmDialog(ConfirmDialog):
    """Confirm Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(ConfirmDialog, self).__init__(*args, **kwargs)


# class WarningDialog(Dialog):
#     """Warning Dialog."""

#     def __init__(self, *args, **kwargs):
#         """Constructor."""
#         super(WarningDialog, self).__init__(*args, **kwargs)


class ErrorDialog(ErrorDialog):
    """Error Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(ErrorDialog, self).__init__(*args, **kwargs)


# class ThumbnailDialog(QtWidgets.QDialog):
#     """Thumbnail Dialog."""

#     def __init__(self, *args, **kwargs):
#         """Constructor."""
#         super(ThumbnailDialog, self).__init__(*args, **kwargs)


# class InputDialog(QtWidgets.QInputDialog):
#     """Input Dialog."""

#     def __init__(self, *args, **kwargs):
#         """Constructor."""
#         super(InputDialog, self).__init__(*args, **kwargs)


class NameInputDialog(InputDialog):
    """Name Input Dialog."""

    def __init__(self, name=None, *args, **kwargs):
        """Constructor."""
        super(NameInputDialog, self).__init__(*args, **kwargs)
        self.setLabelText('Please enter a base name')
        if name:
            self.setTextValue(name)
        else:
            self.setTextValue('New_Character')
