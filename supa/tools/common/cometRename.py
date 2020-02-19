from supa.tools import RunMELTool, get_toolbox_for


class CometRename(RunMELTool):
    """
    <h3>Comet Rename</h3>
    <h5>DESCRIPTION</h5>
    <p>
     A nice renaming utility that allows basic Prefix, Suffix, Search &
     Replace, and Rename+Number methods.  Works properly on any hierarchy,
     even if renaming nodes in the hierarchy out of order.
    </p>
    <h5>AUTHORS</h5>
    <p>
     Michael B. Comet - comet@comet-cartoons.com
     Copyright 2003 Michael B. Comet - All Rights Reserved.
    </p>

    <h5>VERSION</h5>
    <p>1.20 - Feb 28, 2003 - Fixed up code so string Replace won't die</p>
    """

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(
            os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "CometRNM"

    def color(self):
        return 255, 200, 220

    def icon(self):
        return "comet"


CometRename(get_toolbox_for(__file__))
