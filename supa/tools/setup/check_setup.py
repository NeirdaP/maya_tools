import traceback
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class CheckSetup(AMTool):
    """
    <p>
    <h3>Check Setup</h3>
    <br>
    <b><i>
    Run a typical Setup scene Sanity Check on the current scene.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(CheckSetup, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "check"

    def color(self):
        return self.get_color('blue')

    def run(self, session, environment, context_oid):
        super(CheckSetup, self).run(session, environment, context_oid)
        from smks_core.utils.maya import animation
        from smks_core.pipe import sanity_check, tools

        errors = []
        try:
            sanity_check.check_bksn(bksn_name=tools.get_bksn_name())
        except Exception as e:
            errors.append(e)

        try:
            sanity_check.check_msh_grp()
        except Exception as e:
            errors.append(e)

        # try:
        #     sanity_check.check_vray_user_attr()
        # except Exception as e:
        #     errors.append(e)

        try:
            curves = animation.get_anim_curves()
            if curves:
                raise RuntimeError(
                    'Scene contains {} animation curves'.format(len(curves)))
        except Exception as e:
            errors.append(e)

        if errors:
            traceback.print_exc()
            raise RuntimeError(
                "Sanity check failed !\n\n- %s" % '\n- '.join(
                    [str(error) for error in errors]))


CheckSetup(get_toolbox_for(__file__))
