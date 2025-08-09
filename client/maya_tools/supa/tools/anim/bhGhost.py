from maya_tools.supa.tools import Tool, get_toolbox_for
import os


class bhGhost(Tool):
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

    def __init__(self, toolbox):
        super(bhGhost, self).__init__(toolbox)

    def title(self):
        return "bhGhost"

    def icon(self):
        return "bhGhostIcon"

    def color(self):
        return self.get_color('blue')
        # return 255, 200, 255

    def get_mel_file(self):
        from maya_tools.supa.third_party import bhGhost_1_55
        return os.path.join(os.path.dirname(bhGhost_1_55.__file__), "bhGhost.mel")

    def run(self, session, environment, context_oid):
        # import imp
        import maya.mel as mel
        mel.eval('source "%s";' % self.get_mel_file().replace(os.sep, '/'))
        mel.eval('bhGhost;')


bhGhost(get_toolbox_for(__file__))
