from maya_tools.src.tools.abstract.tool import Tool
from maya_tools.src.tools.utils import add_third_party_to_sys_path


class JSPolishTool(Tool):
    """
    <p>
    <h3>AnimPolish
    <i>(by Josh Sobel)</i></h3>
    <br>
    <b><i>
    AnimPolish is a set of deformation concrete that can be used on any polygon
    geometry in Maya 2015+, whether it's animated. Some of the concrete
    can also be used on nurbs curves. The concrete are intended to be used as a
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
    _icon_name = "js_anim_polish"

    def title(self):
        return "JS Polish"

    def color(self):
        return self.ToolColor.ORANGE

    def run(self):

        add_third_party_to_sys_path("js_animPolish")
        from js_animPolish import js_animPolish_ui
        js_animPolish_ui.ui()
