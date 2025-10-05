from maya_tools.src.tools.abstract.tool import Tool


class StickerFaceSetupTool(Tool):
    _icon_name = "stickerface_s"

    def __init__(self):
        super().__init__()
        from maya_tools.src.constants import THIRD_PARTIES_DIR
        import sys
        import os
        sticker_face_path = os.path.join(THIRD_PARTIES_DIR, "stickerface",
                                         "maya")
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

    def run(self):
        # import src.third_party as lib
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
