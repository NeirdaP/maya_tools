from supa.tools import RunMELTool, get_toolbox_for


class RenderPreset(RunMELTool):
    """
    <h3>Render Preset</h3>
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
    <p>1 - ?
    - Script servant a exporter et loader des Set de Light
    Il creera un groupe : "_SET_LIGHTING_" ( si il n'existe pas deja )
    Mettre tous les objets, lumieres que vous voulez exporter dedans.
    NE MARCHE QU'AVEC VRAY pour l'instant.
    </p>
    <p>3 - ?
    - Rajout de l'option pour effacer les noeuds du set lighting ( il se peut qu'il vire plus de noeud que prevu )
    </p>
    <p>4 - ?
    - correction du bug ou on ne pouvait pas connecter le meme noeud dans chaques attribut de l'environement
    ( GI, reflec, refract Background )
    Maintenant on exporte directement le noeud "vraysettings" avec toutes les connections puis on le reimporte,
    ca a pour effet d'overider les connections.
    </p>
    """

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "Preset"

    def color(self):
        return 50, 60, 63

    def icon(self):
        return "render_preset"

    def run(self, session, environment, context_oid):
        import maya.mel

        super(RenderPreset, self).run(session, environment, context_oid)
        maya.mel.eval("renderPreset_V04();")


RenderPreset(get_toolbox_for(__file__))

