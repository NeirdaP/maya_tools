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

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "import"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from supa.lib.py_tools.features.file_dialog.file_tool_facade import (
            FileToolFacade)
        FileToolFacade().run()


FileDialog(get_toolbox_for(__file__))
