import os

from maya_tools.supa.tools import RunMELTool, get_toolbox_for


class GraphEditorTools(RunMELTool):
    """
    <h3>Graph Editor Tools</h3>
    <h5>DESCRIPTION</h5>
    <p>
    Marking menus usable in Graph Editor.
    </p>
    <p>
    </p>
    <h5>AUTHOR</h5>
    <p>
    Unkown
    </p>
    """

    def __init__(self, toolbox):
        super(GraphEditorTools, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "radial_menu"

    def color(self):
        return self.get_color('yellow')

    def get_mel_file(self):
        # import os
        from maya_tools.supa.third_party import graph_editor_tools
        return os.path.join(os.path.dirname(
            graph_editor_tools.__file__), "graph_editor_tools.mel")

    def run(self, session, environment, context_oid):
        import maya.mel as mel
        from maya_tools.supa.tools.am_tool import setup
        setup()
        super(GraphEditorTools, self).run(session, environment, context_oid)
        mel_file = self.get_mel_file()
        mel_file = mel_file.replace('\\', '/')
        print(('mel_file: {}'.format(mel_file)))
        mel.eval('source "{}"'.format(mel_file))


GraphEditorTools(get_toolbox_for(__file__))
