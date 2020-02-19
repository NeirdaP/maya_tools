from supa.tools import RunMELTool, get_toolbox_for


class FollicleConstraint(RunMELTool):
    """
    <h3>Follicle Constraint</h3>
    <h5>DESCRIPTION</h5>
    <p>
    usefull for adding things like buttons and what-not,
    good in cloth sim objects, follicles follow normal angles!
    </p>
    <h6><font weight="bold"/>HOW TO</font></h6><br/>
    <h7><font weight="bold"/>POLYGONS</font></h7>
        <ul>
        <li>Select a vertex,UV,edge or face, or a couple</li>
        <li>Run the tool... done !</li>
        <li>Kinda...</li>
        <li>Select the object you want to move and follow then connect any way you like (parent constraint etc..)</li>
        </ul><br/>
    <h7><font weight="bold"/>NURBS</font></h7>
        <ul>
        <li>Select either surface point or surface UV</li>
        <li>Run the tool, same steps as polygons from here</li>
        </ul>
    </p>
        Things that can cause problems are UV's on top of eachother
    </p>
    <h5>AUTHORS</h5>
    <p>
     Michael Paixao - info@simpletofind.ca
     Please do not alter any information above this line
     it is generated dynamically by Highend3d.com and will
     be changed automatically on any updates.
    </p>

    <h5>VERSION</h5>
    <p>? - May 20, 2009</p>
    """

    def get_mel_file(self):
        import os
        return os.path.join(
            os.path.dirname(__file__),
            os.path.splitext(os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "Follicle"

    def color(self):
        return 88, 78, 120

    def icon(self):
        return "follicle"

    def run(self, session, environment, context_oid):
        import maya.mel

        super(FollicleConstraint, self).run(session, environment, context_oid)
        maya.mel.eval("mFollicle();")


FollicleConstraint(get_toolbox_for(__file__))
