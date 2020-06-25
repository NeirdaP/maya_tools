from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class LockMonk(AMTool):
    """
    <p><h3>
    Rig a selected camera, or create a new one<br>and rig it.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(LockMonk, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "lock"

    def color(self):
        return 220, 50, 0

    def run(self, session, environment, context_oid):
        super(LockMonk, self).run(session, environment, context_oid)
        from smks_core.rigging import rig_tools
        rig_tools.lock_rig()


LockMonk(get_toolbox_for(__file__))
