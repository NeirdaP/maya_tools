from maya_tools.supa.tools import Tool, get_toolbox_for


class StudioLibrary(Tool):

    def __init__(self, toolbox):
        super(StudioLibrary, self).__init__(toolbox)

    def title(self):
        return "Studio Lib."

    def color(self):
        return self.get_color('blue')
        # return 64, 220, 255

    def icon(self):
        return "studio_library"

    def run(self, session, environment, context_oid):
        import supa.third_party as lib
        import sys
        import os

        studiolib_face_path = os.path.join(
            os.path.dirname(lib.__file__), "studiolibrary")
        studiolib_python_path = os.path.join(studiolib_face_path, "src")
        if studiolib_python_path not in sys.path:
            sys.path.append(studiolib_python_path)

        import studiolibrary
        studiolibrary.reload()

        import studiolibrary
        workspace = os.environ.get("STUDIO_LIBRARY_WORKSPACE")
        if workspace and os.path.isdir(workspace):
            studiolibrary.main(
                name=context_oid.split('/', 1)[0], path=workspace)
        else:
            studiolibrary.main()


StudioLibrary(get_toolbox_for(__file__))
