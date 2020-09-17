from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class MasterKey(AMTool):
    """<p><h3>Select destination items and a source item last.</h3></p><br>"""
    def __init__(self, toolbox):
        super(MasterKey, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'key'

    def color(self):
        return 255, 255, 0

    def run(self, session, environment, context_oid):
        super(MasterKey, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.ui.blocs import master_key_ui
        ui = master_key_ui.MaterKeyUi()
        ui.show()


MasterKey(get_toolbox_for(__file__))
