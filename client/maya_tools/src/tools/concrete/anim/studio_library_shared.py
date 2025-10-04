from maya_tools.src.tools.abstract.tool import Tool


class StudioLibraryShared(Tool):
    _icon_name = "studio_library_shared"

    def title(self):
        return "Studio Lib."

    def color(self):
        return self.ToolColor.ORANGE

    def run(self):
        import os
        import sys
        from maya_tools.src.constants import THIRD_PARTIES_DIR

        studiolib_face_path = os.path.join(THIRD_PARTIES_DIR, "studiolibrary")
        studiolib_python_path = os.path.join(studiolib_face_path, "src")
        if studiolib_python_path not in sys.path:
            sys.path.append(studiolib_python_path)

        import studiolibrary
        studiolibrary.reload()

        import studiolibrary
        shared_lib_path = os.path.join('L:', os.path.sep, 'ANIMBANK')
        studiolibrary.main(name=shared_lib_path, path=shared_lib_path)
