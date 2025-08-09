from maya_tools.supa.tools import Tool, get_toolbox_for


class StickerFaceSetup(Tool):

    def __init__(self, toolbox):
        super(StickerFaceSetup, self).__init__(toolbox)
        import supa.third_party as lib
        import sys
        import os
        sticker_face_path = os.path.join(
            os.path.dirname(lib.__file__), "stickerface", "maya")
        if sticker_face_path not in sys.path:
            sys.path.append(sticker_face_path)

        sticker_face_plugin_path = os.path.join(
            sticker_face_path, "stickerface", "plugin")
        MAYA_PLUG_IN_PATH = os.environ.get("MAYA_PLUG_IN_PATH", "")
        MAYA_PLUG_IN_PATH = MAYA_PLUG_IN_PATH.split(';')

        if sticker_face_plugin_path not in MAYA_PLUG_IN_PATH:
            MAYA_PLUG_IN_PATH.append(sticker_face_plugin_path)
            os.environ["MAYA_PLUG_IN_PATH"] = ';'.join(MAYA_PLUG_IN_PATH)

    def title(self):
        return "SF Rig"

    def color(self):
        return 200, 90, 220

    def icon(self):
        return "stickerface_s"

    def run(self, session, environment, context_oid):
        # import supa.third_party as lib
        # import sys
        # import os

        # sticker_face_path = os.path.join(
        #     os.path.dirname(lib.__file__), "stickerface", "maya")
        # if sticker_face_path not in sys.path:
        #     sys.path.append(sticker_face_path)

        # sticker_face_plugin_path = os.path.join(
        #     sticker_face_path, "stickerface", "plugin")
        # MAYA_PLUG_IN_PATH = os.environ.get("MAYA_PLUG_IN_PATH", "")
        # MAYA_PLUG_IN_PATH = MAYA_PLUG_IN_PATH.split(';')

        # if sticker_face_plugin_path not in MAYA_PLUG_IN_PATH:
        #     MAYA_PLUG_IN_PATH.append(sticker_face_plugin_path)
        #     os.environ["MAYA_PLUG_IN_PATH"] = ';'.join(MAYA_PLUG_IN_PATH)

        from stickerface import main_autorig

        # reload(main_autorig)
        main_autorig.main()


StickerFaceSetup(get_toolbox_for(__file__))
