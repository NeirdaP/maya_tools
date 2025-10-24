from maya_tools.src.tools.abstract.tool import Tool


class StudioLibraryTool(Tool):
    _icon_name = "studio_library"

    def title(self):
        return "Studio Lib."

    def color(self):
        return self.ToolColor.BLUE

    def run(self):
        import os
        import sys
        from maya_tools.src.constants import THIRD_PARTIES_DIR
        from smks_core.src.pipe.api import (retrieve_project_name_from_pipe)
        from maya_tools.src.tools.abstract.pipe_directories import (
            resolve_anim_data_directory_from_pipe)
        from smks_core.src.smks_utils.files import prepare_directory

        studiolib_face_path = os.path.join(THIRD_PARTIES_DIR, "studiolibrary")
        studiolib_python_path = os.path.join(studiolib_face_path, "src")
        if studiolib_python_path not in sys.path:
            sys.path.append(studiolib_python_path)

        # add_third_party_to_sys_path()

        import studiolibrary
        studiolibrary.reload()

        # path = os.environ.get("STUDIO_LIBRARY_WORKSPACE")  # Deprecated
        path = resolve_anim_data_directory_from_pipe()
        print(f'path: {path}')
        prepare_directory(path)
        name = retrieve_project_name_from_pipe()
        print(f'name: {name}')
        studiolibrary.main(name, path)


class StudioLibrarySharedTool(Tool):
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
