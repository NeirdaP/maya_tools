from supa.tools import RunPythonTool, get_toolbox_for


class OldShaderImportExport(RunPythonTool):
    """
    <h3>Shader Input Output (Deprecated !)</h3>
    <h5>DESCRIPTION</h5>
    Importe les shaders contenus dans un fichier *.ma
    Applique ces shaders aux objets/faces de la scene en se basant sur le fichier shaderData.shad,
    contenu dans le meme dossier que le fichier *.ma
    Detruit les shaders precedemment assignes aux objects detectes s'ils ne sont plus utilises
    <p>
    </p>
    <h5>AUTHORS</h5>
    <p>
     Lam LE THANH - lam@supamonks.com
     Francois-Maxence DESPLANQUES
     Copyright (C) SUPAMONKS STUDIO

     The information in this file is provided for the exclusive use of the
     licensees of Trocadero Studio.  Such users have the right to use, modify,
     and incorporate this code into other products for purposes authorized
     by the Trocadero Studio license agreement, without fee.
     </p>
    """

    def get_python_file(self):
        import os
        import sys
        sys.path.append(os.path.join(os.path.dirname(__file__)))
        return os.path.join(os.path.dirname(__file__), "_interface_import_export_shaders.py")

    def title(self):
        return "Old Shader IO"

    def color(self):
        return 78, 158, 200

    def icon(self):
        return "old_shader_io"


OldShaderImportExport(get_toolbox_for(__file__))
