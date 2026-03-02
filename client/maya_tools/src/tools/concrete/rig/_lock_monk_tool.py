from maya_tools.src.tools.abstract.am_tool import AMTool


class LockMonkTool(AMTool):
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
    _icon_name = "lock"

    def color(self):
        return self.ToolColor.RED

    def run(self):
        super().run()
        from smks_core.src.pymel.core.nodes.utils import lock_rig
        lock_rig()
