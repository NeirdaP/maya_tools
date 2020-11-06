from supa.tools import RunMELTool, get_toolbox_for


class AbSymMesh(RunMELTool):
    """
    <p>
    <h3>AbSymMesh</h3>
    <br>
    <b><i>
    A useful little script for building symmetrical and asymmetrical
    blendshapes. Check for symmetry, mirror
    and flip polygon geometry, and much more.
    <br>(ok, not much more, but it is pretty useful)
    <br>
    Select a mesh and click "Check Symmetry" to highlight asymmetric vertices.
    <br>
    To use the selection mirror, mirror selected, flip, and revert functions,
    you must first select a symmetrical mesh
    and click "Select Base Geometry."  You can now select a duplicate mesh with
    the same structure,  and you should be
    able to use all of the functions on it.
    Revert, mirror, and flip work on both vertex (component) and object
    selections.
    <br>
    Uncheck "Use Pivot as Origin" to evaluate your objects using the mirror
    axis world origin as your axis of symmetry.
    </i></b></p>
    <p>
    <b><i>
    <h5>AUTHOR</h5>
    <br>
    Brendan Ross - www.supercrumbly.com
    </i></b></p>
    """

    def __init__(self, toolbox):
        super(AbSymMesh, self).__init__(toolbox)

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(
            os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "AbSymMesh"

    def icon(self):
        return "sym_dialog"

    def color(self):
        return self.get_color('yellow')
        # return 150, 55, 220

    def run(self, session, environment, context_oid):
        import maya.mel as mel
        super(AbSymMesh, self).run(session, environment, context_oid)
        mel.eval('abSymMesh')


AbSymMesh(get_toolbox_for(__file__))
