import os

from supa.tools import RunMELTool, get_toolbox_for


class DKAnim(RunMELTool):
    """
    <h3>DK Anim</h3>
    <h5>DESCRIPTION</h5>
    <p>
    DK Anim is for Importing or Exporting animation channels in Maya.
    I wrote dkAnim out of pure frustration with Maya's Animation Import/Export
    plugin.  Specifically I was transferring animation from a stripped down Fast
    Anim file to my full blown Hi-Rez Render file and channels were getting assigned
    to the wrong objects in many cases.  Maya's plugin seems to save channels based
    on hierarchy of your nodes, not necessarily node names.  This can be nice but if
    your hierarchy changes slightly you may get weird results.. channels getting
    assigned to the wrong nodes..etc.  I have also run into files that simply would
    not accept the .anim file at all for no reason that I could fathom.
    </p>
    <p>
    dkAnim relies on node names to map channels to objects.  This way you
    can be sure that if you save a channel attached to Hip.tx that it will get to
    Hip.tx in the destination file.  There are a few options to tweak this which I
    will describe below in the ReadOptions Section.
    </p>
    <p>
    The other nice feature of dkAnim is that is saves all keyable
    attributes for selected nodes.. not just keyed ones.  So if an animator has
    changed a value of an animation control w/out keying it.. that will get saved
    in the .dkanim file and can optionally be transferred into a new file if you
    wish.
    </p>
    <h5>AUTHORS</h5>
    <p>
     Daniel Kramer - daniel@visionart.com
    </p>
    <h5>VERSIONS</h5>
    <p>.96 - July 21st 2000</p>
    <ul>
        <li>
        Apparently attributeQuery mel command doesn't work as expected on character sets.. as a
        result dkAnim was failing to read in animation onto character sets.  This version checks
        for the attribute using 'ls' instead and fixes the problem
        </li>
        <li>
        dkAnim also wrote out channels as "static" when they were being controled
        by something other then a channel (like a point constraint).. now it skips
        over those attributes that are controled by other nodes
        </li>
    </ul>
    """

    def get_mel_file(self):
        return os.path.join(os.path.dirname(__file__), os.path.splitext(
            os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "DK Anim"

    def icon(self):
        return "dk_anim"

    def color(self):
        return self.get_color('purple')
        # return 176, 145, 80

    def run(self, session, environment, context_oid):
        import maya.mel as mel
        super(DKAnim, self).run(session, environment, context_oid)
        mel.eval('dkAnim')


DKAnim(get_toolbox_for(__file__))


class DKAnimErwin(RunMELTool):
    """
    <h3>DK Anim Erwin</h3>
    <h5>DESCRIPTION</h5>
    <p>
    DK Anim is for Importing or Exporting animation channels in Maya.
    I wrote dkAnim out of pure frustration with Maya's Animation Import/Export
    plugin.  Specifically I was transferring animation from a stripped down Fast
    Anim file to my full blown Hi-Rez Render file and channels were getting assigned
    to the wrong objects in many cases.  Maya's plugin seems to save channels based
    on hierarchy of your nodes, not necessarily node names.  This can be nice but if
    your hierarchy changes slightly you may get weird results.. channels getting
    assigned to the wrong nodes..etc.  I have also run into files that simply would
    not accept the .anim file at all for no reason that I could fathom.
    </p>
    <h5>AUTHORS</h5>
    <p>
     Daniel Kramer - daniel@visionart.com
    </p>
    <h5>VERSIONS</h5>
    <p>.98 - July 29th 2011</p>
    <ul>
    <li>Loading Bar!!: Added loading/progress bar when importing and export animation dkanim files!
    This way we get an idea that it is doing something and so we can get an idea of how much
    longer it could possibly take before it's finished.
    </li><li>ESCAPE!! You can escape out of the import or export process when the loading bar is present.
    </li><li>Elapse Time: Prints for elapse time taken to import and export a file.
    As well as the time the process started and ended.
    </li><li>Scene Unit: Added support for writing current scene unit preference setting data to file upon export
    and temporarily set scene unit preference setting upon import of animation
    (and restoring original scene unit setting after import is complete).
    </li><li>.dkanim File type: Using .dkanim as a file filter type for the file browser when importing
    and exporting animation files.
    </ul>
    """

    def title(self):
        return "DK Anim E."

    def color(self):
        return 176, 145, 80

    def icon(self):
        return "dk_anim_e"

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(os.path.basename(__file__))[0] + "Erwin.mel")

    def run(self, session, environment, context_oid):
        import maya.mel as mel
        super(DKAnimErwin, self).run(session, environment, context_oid)
        mel.eval('dkAnimErwin')


DKAnimErwin(get_toolbox_for(__file__))
