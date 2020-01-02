from supa.tools import RunMELTool, get_toolbox_for


class CometMenu(RunMELTool):
    """
    <h3>Comet Menu</h3><br>

    <b>- autoTangent:</b> Animation utility for nicely smoothing tangents but without overshoot.<br>
    <b>- cometAttrEditor:</b> Quick attribute utility to re-order attrs up or down in the channel box.<br>
    <b>- cometJointOrient:</b> Complete Joint Orient script for properly setting up joint axis<br>
    <b>- cometMenu:</b> Builds a menu for all of the scripts found here.<br>
    <b>- cometMirrorMesh:</b> Modeling util for polygon point mirroring, selecting, storing and more. Good for blendshape creation. Requires my free PoseDeformer plugin as it uses one of the nodes.<br>
    <b>- cometRename:</b> Nice rename utility with complete Search/Replace, Prefix, Suffix and AutoNumbering.<br>
    <b>- cometSaveWeights:</b> Save and Reload skin weights by point order or point position.<br>
    <b>- cometSkinWeight:</b> A nice simple UI for setting weights without having to use the Component Editor.<br>
    <b>- cometTransferWeights:</b> Transfer skin weights from one or more joints onto another.<br>
    <b>- libBubbleSort:</b> MEL Library routines for custom bubble sort and comparison procs<br>
    <b>- libMirror:</b> MEL Library routines for mirroring object transforms.<br>
    <b>- libSkin:</b> MEL Library routines for working with skinClusters.<br>
    <b>- libString:</b> MEL Library routines for working with strings.<br>
    <b>- mirrorSelX/Y/Z:</b> Mirrors control objects for rotation behavior<br>
    <b>- offsetConstraint:</b> Lets you set up a Point or Orient contraint keeping offsets using an extra group.<br>
    <b>- snaps:</b> Basic snapping routines for snapping one object onto another.<br>
    <b>- toggleAffected:</b> Toggles the pink Maya display of affected nodes in the viewport.<br>
    <b>- toggleIsolateSelect:</b> Quick way to isolate select objects off and on in a viewport.<br>
    <b>- toggleWireframeOnShaded:</b> Toggles a viewports wireframe on shaded display.<br>
    <b>- toggleXRay:</b> Toggles a viewports XRay display.<br>
    <b>- wireShape:</b> Builds a number of custom control curve shapes.<br>
    <b>- zeroOut:</b> Zero out controls/transforms by inserting an extra group in the hierarchy.<br><br>
    (<b>source: </b>http://www.comet-cartoons.com/melscript.php)<br>
    <p>. </p>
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
        return 255, 150, 0

    def icon(self):
        return "comet_menu"

    def run(self, session, environment, context_oid):
        import maya.mel

        import supa.tools.lib.third_party as lib
        import sys
        import os

        third_party_root_path = os.path.join(os.path.dirname(lib.__file__))
        # if third_party_root_path not in sys.path:
        #     sys.path.append(third_party_root_path)

        comet_root_path = os.path.join(
            third_party_root_path, "cometScripts")
        MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
        MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(';')

        if comet_root_path not in MAYA_SCRIPT_PATH:
            MAYA_SCRIPT_PATH.append(comet_root_path)
            os.environ["MAYA_SCRIPT_PATH"] = ';'.join(MAYA_SCRIPT_PATH)

        super(CometMenu, self).run(session, environment, context_oid)


CometMenu(get_toolbox_for(__file__))

