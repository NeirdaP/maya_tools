from supa.tools import RunMELTool, get_toolbox_for


class AbSymMesh(RunMELTool):
    """
    <h3>AbSymMesh</h3>
    <h5>DESCRIPTION</h5>
    <p>
    A useful little script for building symmetrical and asymmetrical blendshapes.  Check for symmetry, mirror
    and flip polygon geometry, and much more.
    </p>
    <p>(ok, not much more, but it is pretty useful)</p>
    <h6>directions</h6>
    <p>It should be fairly self explanatory, but here goes.
    Select a mesh and click "Check Symmetry" to highlight asymmetric vertices.
    </p>
    <p>
    To use the selection mirror, mirror selected, flip, and revert functions, you must first select a symmetrical mesh
    and click "Select Base Geometry."  You can now select a duplicate mesh with the same structure,  and you should be
    able to use all of the functions on it.
    Revert, mirror, and flip work on both vertex (component) and object selections.
    </p>
    <p>
    Uncheck "Use Pivot as Origin" to evaluate your objects using the mirror axis world origin as
    your axis of symmetry.
    </p>
    <p>That's it.  I hope you find it useful.</p>
    <h5>AUTHORS</h5>
    <p>
     Brendan Ross - www.supercrumbly.com
    </p>
    <h5>VERSIONS</h5>
    <p>? - 09.20.2004 - "Select Moved Verts" button will select vertices that have been moved relative to the base mesh.
    </p>
    <p>? - 3.21.2005 - Added progress bar for "Select Moved Verts".  I love progress bars.</p>
    <p>? - 10.12.2006 - Added popupMenu to "Revert Selected to Base" button to revert by a given percentage. </p>
    Added $abSymProgBarThresh to adjust the number of verts included in an operation before a progress bar
     will be displayed (adjust higher for faster computers).</p>
    <p>? - 10.25.2006 - Added a slider to dynamically revert selected verts to base object.
    The slider only works on vertex selections, not on the object level (too slow).
    You can now specify alternate versions of the base mesh to revert to as well.  Improved performance of revert.</p>
    <p>? - 12.04.2006 - It should now work in Maya 8.</p>
    <p>? - 4.12.2008 - Added operations menu.  Allows you to copy, add and subtract blendshapes from one another.</p>
    <p>? - 1.29.2009 - Added limited ability to establish symmetry.</p>
    <p>? - 9.19.2013 - Added "Attempt To Restore Symmetry" to (new) "Tools" menu.</p>
    <p>1.91 - 10.28.2013 - Added float field to the revert slider.
    Fixed issue with duplicate menu name preventing script from loading. </p>
    """

    def __init__(self, toolbox):
        super(AbSymMesh, self).__init__(toolbox)

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "AbSymMesh"

    def icon(self):
        return "ab_sym_mesh"

    def color(self):
        return 150, 55, 220

    def run(self, session, environment, context_oid):
        import maya.mel as mel
        super(AbSymMesh, self).run(session, environment, context_oid)
        mel.eval('abSymMesh')


AbSymMesh(get_toolbox_for(__file__))
