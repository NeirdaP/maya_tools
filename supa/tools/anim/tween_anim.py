from supa.tools import RunPythonTool, get_toolbox_for


class TweenMachine(RunPythonTool):
    """
    <h3>Gamma Attribute</h3>
    <h5>DESCRIPTION</h5>
     Tool for creating breakdown or "tween" keyframes between the
    previous and next keys, using a slider to adjust the bias/weight
    that the surrounding keys have over the new key.
    <p>
    </p>
    <h5>AUTHORS</h5>
    <p>
     Justin S Barrett
     </p>
    <h5>VERSION</h5>
    """

    def get_python_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), "tweenMachine.py")

    def title(self):
        return "Tween Mach."

    def color(self):
        return 78, 158, 200

    def icon(self):
        return "tweenMachine"

    def run(self, session, environment, context_oid):
        tweenMachine = super(TweenMachine, self).run(session, environment, context_oid)
        tweenMachine.start()


TweenMachine(get_toolbox_for(__file__))
