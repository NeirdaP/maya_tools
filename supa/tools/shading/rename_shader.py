from supa.tools import RunMELTool, get_toolbox_for


class RenameShader(RunMELTool):
    """
    <h3>Rename Shader</h3>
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

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "RNM"

    def color(self):
        return 255, 157, 165

    def icon(self):
        return "rename"


RenameShader(get_toolbox_for(__file__))

