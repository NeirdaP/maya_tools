from supa.tools import Tool, get_toolbox_for


class JSPolish(Tool):

    def __init__(self, toolbox):
        super(JSPolish, self).__init__(toolbox)

    def title(self):
        return "JS Polish"

    def color(self):
        return 148, 90, 99

    def icon(self):
        return "anim_polish"

    def run(self, session, environment, context_oid):
        import supa.tools.lib.third_party as lib
        import sys
        import os

        anim_polish_path = os.path.join(os.path.dirname(lib.__file__), "js_animPolish")
        if anim_polish_path not in sys.path:
            sys.path.append(anim_polish_path)

        from js_animPolish import js_animPolish_ui
        js_animPolish_ui.ui()


JSPolish(get_toolbox_for(__file__))
