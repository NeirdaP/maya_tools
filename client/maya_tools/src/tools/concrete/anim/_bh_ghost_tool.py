from maya_tools.src.tools.abstract.tool import Tool


class bhGhostTool(Tool):
    """
    <h3>bhGhost</h3>
    <h5>DESCRIPTION</h5>
    <h6>Ghosting/onion skinning in 3D</h6>
    <p>
    See explanatory video here : https://vimeo.com/218632770
    </p>
    <p>
    <h5>AUTHORS</h5>
    Brian Horgan - http://www.graphite9.com/MayaDownloads.html
    </p>
    <p><h5>VERSION</h5>1.55</p>
    <p></p>
    <br>
    """
    _icon_name = "bhGhostIcon"

    def title(self):
        return "bhGhost"

    def color(self):
        return self.ToolColor.BLUE

    def get_mel_file(self):
        from pathlib import Path
        from maya_tools.src.third_party import bhGhost_1_55
        return Path(bhGhost_1_55.__file__).parent / "bhGhost.mel"

    def run(self):
        from pathlib import Path
        import maya.mel as mel
        # mel.eval('source "%s";' % self.get_mel_file().replace(os.sep, '/'))
        mel_file = Path(self.get_mel_file())
        mel.eval(f'source "{mel_file.as_posix()}"; bhGhost;')
