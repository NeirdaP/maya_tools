from maya_tools.supa.tools import RunPythonTool, get_toolbox_for


class TweenMachine(RunPythonTool):
    """
    <h3>tweenMachine</h3>
    <h5>DESCRIPTION</h5>
<h6>The easiest way to create breakdown poses in Maya</h6>
    <p>
    Say you're creating poses for your character with stepped keys, and have created key poses on frames 1 and 10.
You want to make a breakdown pose on frame 7, but you want it to favor the first pose by 70%. The following comparison
shows how this would be accomplished both with and without tweenMachine.
    </p>
    <p>
    <h5>AUTHORS</h5>
    Justin S Barrett - http://www.justinsbarrett.com<br>
    Alex Widener - https://github.com/alexwidener
    </p>
    <p><h5>VERSION</h5>3.0.0</p>
    <p></p>
    <br>
    """

    def get_python_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), "tweenMachine.py")

    def title(self):
        return "Tween Mach."

    def color(self):
        return self.get_color('orange')
        # return 230, 220, 180

    def icon(self):
        return "tweenMachine"

    def run(self, session, environment, context_oid):
        import supa.third_party as lib
        import sys
        import os

        tween_path = os.path.join(os.path.dirname(lib.__file__), "tweenMachine")
        tween_python_path = os.path.join(tween_path, "python")
        if tween_python_path not in sys.path:
            sys.path.append(tween_python_path)

        tweenMachine = super(TweenMachine, self).run(session, environment, context_oid)
        tweenMachine.start()


TweenMachine(get_toolbox_for(__file__))
