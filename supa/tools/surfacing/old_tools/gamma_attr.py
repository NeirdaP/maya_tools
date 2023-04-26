from supa.tools import RunPythonTool, get_toolbox_for


class GammaAttribute(RunPythonTool):
    """
    <h3>Gamma Attribute</h3>
    <h5>DESCRIPTION</h5>
    <p>
    </p>
    <h5>AUTHORS</h5>
    <p>
     Lam LE THANH - lam@supamonks.com
     Copyright (C) SUPAMONKS STUDIO

     The information in this file is provided for the exclusive use of the
     licensees of Trocadero Studio.  Such users have the right to use, modify,
     and incorporate this code into other products for purposes authorized
     by the Trocadero Studio license agreement, without fee.
     </p>
    <h5>VERSION</h5>
    """

    def get_python_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), "../gammaAttribute_V03.py")

    def title(self):
        return "Gamma Attr"

    def color(self):
        return 78, 158, 200

    def icon(self):
        return "curve"


GammaAttribute(get_toolbox_for(__file__))
