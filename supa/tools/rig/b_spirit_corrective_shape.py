from supa.tools import RunMELTool, get_toolbox_for
from smks_core.src.logging.singletons import LOGGER


class BSpiritCorrectiveShape(RunMELTool):
    """
    <p>
    <h3>BSpiritCorrectiveShape</h3>
    <br>
    <b><i>
    Create a corrective blendShape for your binded mesh
    </i></b>
    </P>
    """

    def get_mel_file(self):
        import os
        import supa.third_party as lib

        # path = os.path.join(
        #     os.path.dirname(os.path.dirname(__file__)),
        #     'lib',
        #     'third_party',
        #     'christian_breitling_scripts',
        #     'BSpiritCorrectiveShape.mel')

        third_party_root_path = os.path.join(os.path.dirname(lib.__file__))
        LOGGER.info('third_party_root_path: {}'.format(third_party_root_path))
        # if third_party_root_path not in sys.path:
        #     sys.path.append(third_party_root_path)

        path = os.path.join(
            third_party_root_path, "christian_breitling_scripts",
            'BSpiritCorrectiveShape.mel')

        LOGGER.info('path: {}'.format(path))

        return path
        # return "third_party/cometScripts/cometMenu.mel;"

    def title(self):
        return "BSpirit"

    def color(self):
        return self.get_color('violet')
        # return 148, 66, 191

    def icon(self):
        return "BSpiritCorrectiveShape"

    def run(self, session, environment, context_oid):
        import supa.third_party as lib
        import os
        import maya.mel

        third_party_root_path = os.path.join(os.path.dirname(lib.__file__))
        LOGGER.info('third_party_root_path: {}'.format(third_party_root_path))
        # if third_party_root_path not in sys.path:
        #     sys.path.append(third_party_root_path)

        bspirit_root_path = os.path.join(
            third_party_root_path, "christian_breitling_scripts")
        MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
        MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(';')
        LOGGER.info('bspirit_root_path: {}'.format(bspirit_root_path))

        if bspirit_root_path not in MAYA_SCRIPT_PATH:
            LOGGER.info('Adding bspirit_root_path to MAYA_SCRIPT_PATH')
            MAYA_SCRIPT_PATH.append(bspirit_root_path)
            os.environ["MAYA_SCRIPT_PATH"] = ';'.join(MAYA_SCRIPT_PATH)

        super(BSpiritCorrectiveShape, self).run(
            session, environment, context_oid)
        maya.mel.eval("BSpiritCorrectiveShape;")


BSpiritCorrectiveShape(get_toolbox_for(__file__))
