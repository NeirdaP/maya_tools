from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class MasterKeyTool(AMTool):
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
    facade = None

    def __init__(self, toolbox):
        super().__init__(toolbox)

    def title(self):
        return 'Master Key Tool'

    def icon(self):
        return 'key'

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from supa.lib.py_tools.features.master_key.facade import (
            MasterKeyToolFacade)
        self.facade = MasterKeyToolFacade()
        self.facade.run()


MasterKeyTool(get_toolbox_for(__file__))
