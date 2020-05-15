import traceback
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class CheckMod(AMTool):
    """
    <p><h3>
    Rig a selected camera, or create a new one<br>and rig it.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(CheckMod, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "check"

    def color(self):
        return 0, 220, 240

    def run(self, session, environment, context_oid):
        super(CheckMod, self).run(session, environment, context_oid)
        from smks_core.pipe import sanity_check, tools
        bksn_name = tools.get_bksn_name()

        errors = []
        try:
            sanity_check.check_bksn(bksn_name=bksn_name)
        except Exception as e:
            errors.append(e)

        try:
            sanity_check.check_msh_grp()
        except Exception as e:
            errors.append(e)

        try:
            sanity_check.check_vray_user_attr()
        except Exception as e:
            errors.append(e)

        if errors:
            traceback.print_exc()
            raise RuntimeError(
                "Sanity check failed !\n\n- %s" % '\n- '.join(
                    [str(error) for error in errors]))


CheckMod(get_toolbox_for(__file__))
