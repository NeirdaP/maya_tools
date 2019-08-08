from supa.tools import Tool, get_toolbox_for


class OpenVrak(Tool):
    """
    <h3>Open Vrak</h3>
    """

    def __init__(self, toolbox):
        super(OpenVrak, self).__init__(toolbox)

    def title(self):
        return "Vrak"

    def icon(self):
        return "vrak"

    def color(self):
        return 189, 33, 128

    @classmethod
    def do_show_vrak(cls, proj_name, project_python_path):
        try:
            from smks_studio.flow.organ.organ_procs.maya import vrak_embedded as maya_vrak_embedded
        except ImportError:
            raise RuntimeError("No Kabaret environment found ! Cannot load Vrak")
        main_window = maya_vrak_embedded.current_window()
        if main_window and main_window.isVisible():
            main_window.activateWindow()
        else:
            maya_vrak_embedded.reboot()
        maya_vrak_embedded.show(proj_name, project_python_path)

    def run(self, session, environment, context_oid):
        o = session.get_actor('Flow').get_object(context_oid)
        project = o.root().project()

        project_name = project.name()
        project_python_path = project.get_tools_path()
        self.do_show_vrak(project_name, project_python_path)


OpenVrak(get_toolbox_for(__file__))
