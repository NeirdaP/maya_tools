from supa.lib.py_tools.features.file_dialog.controller import \
    FileDialogController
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
        super().__init__(toolbox)
        self.model = None
        self.view = None
        self.controller = None

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "import"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from supa.lib.py_tools.features.file_dialog.model import (
            FileDialogModel)
        from supa.lib.py_tools.features.file_dialog.view import FileDialog
        self.controller = FileDialogController(model=FileDialogModel(),
                                               view=FileDialog())
        self.controller.run()


FileDialog(get_toolbox_for(__file__))
