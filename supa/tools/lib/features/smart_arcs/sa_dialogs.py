"""Sa Dialogs Module."""
from qtpy import QtCore, QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import dialogs as my_dialogs
# reload(my_dialogs)


# class SidesDialog(dialogs.Dialog):
#     """Sides Dialog."""

#     def __init__(self, *args, **kwargs):
#         """Constructor."""
#         message = 'Please choose sides and optionnally rename them.'
#         super(SidesDialog, self).__init__(message=message, *args, **kwargs)

# print ('before', my_dialogs.Dialog)
class SidesDialog(my_dialogs.Dialog):
    def __init__(self, parent=None):
        print 'after', my_dialogs.Dialog, SidesDialog.__bases__, my_dialogs.Dialog is SidesDialog.__bases__[0]
        super(SidesDialog, self).__init__(parent=parent)
        # super(SidesDialog, self).__init__(message='Salut', *args, **kwargs)
        pass