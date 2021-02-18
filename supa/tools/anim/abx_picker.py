import os

from supa.tools import RunMELTool, get_toolbox_for


class AbxPicker(RunMELTool):
    """
    <h3>Abx Picker</h3>
    <h5>DESCRIPTION</h5>
    <p>
    abxPicker provides artists, animators, and character TDs with an intuitive
    interface for creating and using custom character control interfaces.
    Using drag and drop, you can create, position, resize, and edit buttons to
    select character controls.
    </p>
    <p>
    Choose your options of what channel to copy and paste.
    Select the target and hit paste.
    </p>
    <h5>AUTHORS</h5>
    <p>
    2012 J. Adam Burke  - http://www.adamburke.net
    </p>
    """

    def __init__(self, toolbox):
        super(AbxPicker, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "abxPicker"

    def color(self):
        return self.get_color('yellow')

    def get_mel_file(self):
        # import os
        return os.path.join(os.path.dirname(__file__), "abxPicker.mel")

    def run(self, session, environment, context_oid):
        import maya.mel as mel
        super(AbxPicker, self).run(session, environment, context_oid)
        mel.eval('abxPicker();')


AbxPicker(get_toolbox_for(__file__))
