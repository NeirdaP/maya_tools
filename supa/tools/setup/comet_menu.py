from supa.tools import RunMELTool, get_toolbox_for


class CometMenu(RunMELTool):
    """
    <h3>yzWeightSave2</h3>
    <h5>DESCRIPTION</h5>
    <p>
    manage your skinClusters with black magic, now works with clusters!
    </p>
    """

    def get_mel_file(self):
        import os
        path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'lib',
            'third_party',
            'cometScripts',
            'cometMenu.mel')
        print 'path: {}'.format(path)
        return path
        # return "third_party/cometScripts/cometMenu.mel;"

    def title(self):
        return "CometMenu"

    def color(self):
        return 189, 78, 99

    def icon(self):
        return "comet_menu"

    # def run(self, session, environment, context_oid):
    #     import maya.mel

    #     super(CometMenu, self).run(session, environment, context_oid)
    #     maya.mel.eval("")


CometMenu(get_toolbox_for(__file__))

