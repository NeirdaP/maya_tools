from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class LockMonk(AMTool):
    """
    <p>
    <h3>Lock Automonk.</h3>
    <br>
    <b><i>
    Lock nulls, grps, and offsets to protect the rig from being altered during
    animation.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(LockMonk, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "lock"

    def color(self):
        return self.get_color('red')
        # return 220, 50, 0

    def run(self, session, environment, context_oid):
        super(LockMonk, self).run(session, environment, context_oid)
        from smks_core.maya.rigging import rig_tools
        rig_tools.lock_rig()


LockMonk(get_toolbox_for(__file__))
