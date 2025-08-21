from maya_tools.src.tools import RunMELTool, get_toolbox_for


class CometMenu(RunMELTool):
    """
    <p>
    <h3>Comet Menu</h3>
    <br>
    <b><i>
    - autoTangent: Animation utility for nicely smoothing tangents but without
    overshoot.
    <br>
    - cometAttrEditor: Quick attribute utility to re-order attrs up or down in
    the channel box.
    <br>
    - cometJointOrient: Complete Joint Orient script for properly setting up
    joint axis
    <br>
    - cometMenu: Builds a menu for all of the scripts found here.
    - cometMirrorMesh: Modeling util for polygon point mirroring, selecting,
    storing and more. Good for blendshape creation. Requires my free
    PoseDeformer plugin as it uses one of the nodes.
    <br>
    - cometRename: Nice rename utility with complete Search/Replace, Prefix,
    Suffix and AutoNumbering.
    <br>
    - cometSaveWeights: Save and Reload skin weights by point order or point
    position.
    <br>
    - cometSkinWeight: A nice simple UI for setting weights without having to
    use the Component Editor.
    <br>
    - cometTransferWeights: Transfer skin weights from one or more joints onto
    another.
    <br>
    - libBubbleSort: MEL Library routines for custom bubble sort and comparison
     procs
     <br>
    - libMirror: MEL Library routines for mirroring object transforms.
    <br>
    - libSkin: MEL Library routines for working with skinClusters.
    <br>
    - libString: MEL Library routines for working with strings.
    <br>
    - mirrorSelX/Y/Z: Mirrors control objects for rotation behavior
    <br>
    - offsetConstraint: Lets you set up a Point or Orient contraint keeping
    offsets using an extra group.
    <br>
    - snaps: Basic snapping routines for snapping one object onto another.
    <br>
    - toggleAffected: Toggles the pink Maya display of affected nodes in the
    viewport.
    <br>
    - toggleIsolateSelect: Quick way to isolate select objects off and on in a
    viewport.
    <br>
    - toggleWireframeOnShaded: Toggles a viewports wireframe on shaded display.
    <br>
    - toggleXRay: Toggles a viewports XRay display.
    <br>
    - wireShape: Builds a number of custom control curve shapes.
    <br>
    - zeroOut: Zero out controls/transforms by inserting an extra group in the
    hierarchy.
    <br>
    (source: http://www.comet-cartoons.com/melscript.php)
    </i></b>
    </p>
    """
    def get_mel_file(self):
        import os
        from maya_tools.src.tools.constants import THIRD_PARTIES_DIR

        third_party_root_path = os.path.join(THIRD_PARTIES_DIR)
        path = os.path.join(
            third_party_root_path, 'cometScripts', 'cometMenu.mel')
        print('path: {}'.format(path))
        return path

    def title(self):
        return "CometMenu"

    def color(self):
        return self.get_color('orange')

    def icon(self):
        return "comet_menu"

    def run(self, session, environment, context_oid):
        import os
        from maya_tools.src.tools.constants import THIRD_PARTIES_DIR

        third_party_root_path = os.path.join(THIRD_PARTIES_DIR)
        comet_root_path = os.path.join(third_party_root_path, "cometScripts")
        MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
        MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(';')

        if comet_root_path not in MAYA_SCRIPT_PATH:
            MAYA_SCRIPT_PATH.append(comet_root_path)
            os.environ["MAYA_SCRIPT_PATH"] = ';'.join(MAYA_SCRIPT_PATH)

        super(CometMenu, self).run(session, environment, context_oid)


CometMenu(get_toolbox_for(__file__))
