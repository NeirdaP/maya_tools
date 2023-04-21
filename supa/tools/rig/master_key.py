from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class MasterKey(AMTool):
    """
    <p>
    <h3>Master Key</h3>
    <br>
    <b><i>
    Interface with tools to help reveal locked rigs, references geometries,
    shape histories, etc...
    </i></b>
    </p>
    """
    def __init__(self, toolbox):
        super(MasterKey, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'key'

    def color(self):
        return self.get_color('yellow')
        # return 255, 255, 0

    def run(self, session, environment, context_oid):
        super(MasterKey, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.widgets import master_key_ui
        ui = master_key_ui.MaterKeyUi()
        ui.show()


MasterKey(get_toolbox_for(__file__))
