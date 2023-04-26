from supa.tools import RunMELTool, get_toolbox_for


class SmoothDisplayManager(RunMELTool):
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
    <p>2 - ?
    - Optimisation du script , l'utilisateur doit selectionner les objets pour l'optimisation.
    </p>
    <p>3- 01/07/2013
    - Optimisation du script , l'utilisateur doit selectionner les objets pour l'optimisation et non les Groupes
    </p>
    """

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), "../smoothDisplayManager_V03.mel")

    def title(self):
        return "Smooth Display"

    def color(self):
        return 250, 160, 163

    def icon(self):
        return "smooth_display"

    def run(self, session, environment, context_oid):
        import maya.mel

        super(SmoothDisplayManager, self).run(session, environment, context_oid)
        maya.mel.eval("smoothDisplayManager_V03();")


SmoothDisplayManager(get_toolbox_for(__file__))

