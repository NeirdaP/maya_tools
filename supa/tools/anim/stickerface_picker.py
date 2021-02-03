from supa.tools import Tool, get_toolbox_for


class StickerFacePicker(Tool):

    def __init__(self, toolbox):
        super(StickerFacePicker, self).__init__(toolbox)

    def title(self):
        return "SF Picker"

    def color(self):
        return self.get_color('blue')
        # return 200, 90, 220

    def icon(self):
        return "stickerface_p"

    def run(self, session, environment, context_oid):
        import supa.third_party as lib
        import sys
        import os

        sticker_face_path = os.path.join(os.path.dirname(lib.__file__), "stickerface")
        sticker_python_path = os.path.join(sticker_face_path, "maya")
        if sticker_python_path not in sys.path:
            sys.path.append(sticker_python_path)

        sticker_face_plugin_path = os.path.join(sticker_python_path, "stickerface", "plugin")
        MAYA_PLUG_IN_PATH = os.environ.get("MAYA_PLUG_IN_PATH", "")
        MAYA_PLUG_IN_PATH = MAYA_PLUG_IN_PATH.split(';')

        if sticker_face_plugin_path not in MAYA_PLUG_IN_PATH:
            MAYA_PLUG_IN_PATH.append(sticker_face_plugin_path)
            os.environ["MAYA_PLUG_IN_PATH"] = ';'.join(MAYA_PLUG_IN_PATH)

        from stickerface import main_picker

        # reload(main_picker)
        main_picker.main()


StickerFacePicker(get_toolbox_for(__file__))
