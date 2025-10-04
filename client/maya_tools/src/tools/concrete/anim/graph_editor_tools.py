import os

from maya_tools.src.tools.abstract.run_mel_tool import RunMELTool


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

    _icon_name = "radial_menu"

    def color(self):
        return self.ToolColor.YELLOW

    def get_mel_file(self):
        # import os
        from maya_tools.src.third_party import graph_editor_tools
        return os.path.join(os.path.dirname(
            graph_editor_tools.__file__), "graph_editor_tools.mel")

    def run(self):
        import maya.mel as mel
        from maya_tools.src.tools.abstract.am_tool import setup
        setup()
        super(GraphEditorTools, self).run()
        mel_file = self.get_mel_file()
        mel_file = mel_file.replace('\\', '/')
        print(('mel_file: {}'.format(mel_file)))
        mel.eval('source "{}"'.format(mel_file))
