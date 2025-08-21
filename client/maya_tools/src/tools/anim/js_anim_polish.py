from maya_tools.src.tools import Tool, get_toolbox_for


class JSPolish(Tool):
    """
    <p>
    <h3>AnimPolish
    <i>(by Josh Sobel)</i></h3>
    <br>
    <b><i>
    AnimPolish is a set of deformation tools that can be used on any polygon
    geometry in Maya 2015+, whether or not it's animated. Some of the tools
    can also be used on nurbs curves. The tools are intended to be used as a
    final step on finished animation. However, depending on your workflow, you
    may still be able to update animation after working in the polish step.
    Hover over any UI element to see summarized instructions about each tool.
    It is recommended to use this tool while animation evaluation is set to
    'DG'. You can quickly toggle this with 'Toggle DG/Parallel' at the top of
    the AnimPolish UI.
    <h5>https://www.joshsobelrigs.com/animpolish-documentation</h5>
    </b></i>
    </p>
    """

    def __init__(self, toolbox):
        super(JSPolish, self).__init__(toolbox)

    def title(self):
        return "JS Polish"

    def color(self):
        return self.get_color('orange')

    def icon(self):
        return "js_anim_polish"

    def run(self, session, environment, context_oid):
        import os
        import sys
        from maya_tools.src.tools.constants import THIRD_PARTIES_DIR

        anim_polish_path = os.path.join(THIRD_PARTIES_DIR, "js_animPolish")
        if anim_polish_path not in sys.path:
            sys.path.append(anim_polish_path)

        from js_animPolish import js_animPolish_ui
        js_animPolish_ui.ui()


JSPolish(get_toolbox_for(__file__))
