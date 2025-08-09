from maya_tools.supa.tools import Tool, get_toolbox_for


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
        # workspace = os.environ.get("STUDIO_LIBRARY_WORKSPACE")
        shared_lib_path = os.path.join('L:', os.path.sep, 'ANIMBANK')
        # if workspace and os.path.isdir(workspace):
        #     project_path = context_oid.split('/', 1)[0]
        #     print 'project_path: {}'.format(project_path)
        #     shared_lib_path = os.path.join('L:', os.path.sep, 'ANIMBANK')
        #     print 'shared_lib_path: {}'.format(shared_lib_path)
        #     studiolibrary.main(name=shared_lib_path, path=workspace)
        # else:
        #     studiolibrary.main()

        studiolibrary.main(name=shared_lib_path, path=shared_lib_path)


StudioLibraryShared(get_toolbox_for(__file__))
