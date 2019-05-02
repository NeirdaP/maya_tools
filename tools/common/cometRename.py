from tools import RunMELTool, get_toolbox


class CometRename(RunMELTool):

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "RNM"

    def color(self):
        return 255, 200, 220

    def icon(self):
        return "comet"


CometRename(get_toolbox("Common"))

