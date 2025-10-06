from maya_tools.src.tools.abstract.run_mel_tool import RunMELTool


class GraphEditorTool(RunMELTool):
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
        from pathlib import Path
        return Path(__file__).parent /  "graph_editor_tools.mel"

    def run(self):
        import maya.mel as mel
        from maya_tools.src.tools.abstract.am_tool import setup
        setup()
        super().run()
        mel_file = self.get_mel_file()
        mel_file = mel_file.replace('\\', '/')
        print(('mel_file: {}'.format(mel_file)))
        mel.eval('source "{}"'.format(mel_file))
