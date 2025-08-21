from maya_tools.src.tools import Tool, get_toolbox_for


class StudioLibraryShared(Tool):

    def __init__(self, toolbox):
        super(StudioLibraryShared, self).__init__(toolbox)

    def title(self):
        return "Studio Lib."

    def color(self):
        return self.get_color('orange')
        # return 64, 220, 255

    def icon(self):
        return "studio_library_shared"

    def run(self, session, environment, context_oid):
        import os
        import sys
        from maya_tools.src.tools.constants import THIRD_PARTIES_DIR

        studiolib_face_path = os.path.join(THIRD_PARTIES_DIR, "studiolibrary")
        studiolib_python_path = os.path.join(studiolib_face_path, "src")
        if studiolib_python_path not in sys.path:
            sys.path.append(studiolib_python_path)

        import studiolibrary
        studiolibrary.reload()

        import studiolibrary
        shared_lib_path = os.path.join('L:', os.path.sep, 'ANIMBANK')
        studiolibrary.main(name=shared_lib_path, path=shared_lib_path)


StudioLibraryShared(get_toolbox_for(__file__))
