import traceback

from maya_tools.src.tools.abstract.am_tool import AMTool


class CheckModTool(AMTool):
    """
    <p>
    <h3>Check Mod</h3>
    <br>
    <b><i>
    Run a typical Mod scene Sanity Check on the current scene.
    </b></i>
    </p>
    """
    _icon_name = 'check'

    def title(self):
        return 'Check Mod'

    def color(self):
        return self.ToolColor.BLUE

    def run(self):
        super().run()

        from smks_core.src.pipe.sanity_check import check_bksn, check_msh_grp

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
