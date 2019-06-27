from supa.tools import Tool, get_toolbox_for


class StudioLibrary(Tool):

    def __init__(self, toolbox):
        super(StudioLibrary, self).__init__(toolbox)

    def title(self):
        return "Studio Lib."

    def color(self):
        return 64, 220, 255

    def icon(self):
        return "studio_library"

    def run(self, session, environment, context_oid):
        import supa.tools.lib.third_party as lib
        import sys
        import os

        sticker_face_path = os.path.join(os.path.dirname(lib.__file__), "studiolibrary")
        sticker_python_path = os.path.join(sticker_face_path, "src")
        if sticker_python_path not in sys.path:
            sys.path.append(sticker_python_path)

        import studiolibrary
        studiolibrary.reload()

        import studiolibrary
        studiolibrary.main()


StudioLibrary(get_toolbox_for(__file__))
