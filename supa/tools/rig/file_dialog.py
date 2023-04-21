from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class FileDialog(AMTool):
    """
    <p>
    <h3>File Dialog</h3>
    <br>
    <b><i>
    Open File Dialog.
    </b></i>
    </p>
    """

    def __init__(self, toolbox):
        super(FileDialog, self).__init__(toolbox)

    @property
    def selected_items(self):
        from smks_core.utils.maya import selection
        selected_items = selection.get_selected_items()
        if not selected_items:
            raise RuntimeError(
                'Select destination item(s) and then a source skinned item '
                'last.')
        return selected_items

    @property
    def source_geo(self):
        return self.selected_items[-1]

    @property
    def destination_geometries(self):
        return self.selected_items[:-1]

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "import"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(FileDialog, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import file_dialog
        self.model = file_dialog.FileDialogModel()
        self.dialog = file_dialog.FileDialog(self.model)
        self.dialog.show()


FileDialog(get_toolbox_for(__file__))
