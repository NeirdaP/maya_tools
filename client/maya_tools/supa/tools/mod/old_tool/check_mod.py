import traceback

from smks_core.pipe.sanity_check import check_bksn, check_msh_grp
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class CheckMod(AMTool):
    """
    <p>
    <h3>Check Mod</h3>
    <br>
    <b><i>
    Run a typical Mod scene Sanity Check on the current scene.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(CheckMod, self).__init__(toolbox)

    def title(self):
        return 'Check Mod'

    def icon(self):
        return "check"

    def color(self):
        return self.get_color('blue')

    def run(self, session, environment, context_oid):
        super(CheckMod, self).run(session, environment, context_oid)
        from smks_core.pipe import sanity_check

        errors = []
        try:
            check_bksn(bksn_name=get_bksn_name())
        except Exception as e:
            errors.append(e)

        try:
            check_msh_grp()
        except Exception as e:
            errors.append(e)

        # try:
        #     sanity_check.check_vray_user_attr()
        # except Exception as e:
        #     errors.append(e)

        if errors:
            traceback.print_exc()
            raise RuntimeError(
                "Sanity check failed !\n\n- %s" % '\n- '.join(
                    [str(error) for error in errors]))


CheckMod(get_toolbox_for(__file__))
