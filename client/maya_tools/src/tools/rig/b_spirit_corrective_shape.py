from maya_tools.src.tools import RunMELTool, get_toolbox_for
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
        from maya_tools.src.tools.constants import THIRD_PARTIES_DIR

        # path = os.path.join(
        #     os.path.dirname(os.path.dirname(__file__)),
        #     'lib',
        #     'third_party',
        #     'christian_breitling_scripts',
        #     'BSpiritCorrectiveShape.mel')

        third_party_root_path = os.path.join(THIRD_PARTIES_DIR)
        LOGGER.info(f'third_party_root_path: {third_party_root_path}')
        # if third_party_root_path not in sys.path:
        #     sys.path.append(third_party_root_path)

        path = os.path.join(third_party_root_path,
                            "christian_breitling_scripts",
                            'BSpiritCorrectiveShape.mel')
        LOGGER.info(f'path: {path}')

        return path

    def title(self):
        return "BSpirit"

    def color(self):
        return self.get_color('violet')

    def icon(self):
        return "BSpiritCorrectiveShape"

    def run(self, session, environment, context_oid):
        import os
        import maya.mel
        from maya_tools.src.tools.constants import THIRD_PARTIES_DIR

        third_party_root_path = os.path.join(THIRD_PARTIES_DIR)
        LOGGER.info(f'third_party_root_path: {third_party_root_path}')
        # if third_party_root_path not in sys.path:
        #     sys.path.append(third_party_root_path)

        bspirit_root_path = os.path.join(third_party_root_path,
                                         "christian_breitling_scripts")
        MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
        MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(';')
        LOGGER.info(f'bspirit_root_path: {bspirit_root_path}')

        if bspirit_root_path not in MAYA_SCRIPT_PATH:
            LOGGER.info('Adding bspirit_root_path to MAYA_SCRIPT_PATH')
            MAYA_SCRIPT_PATH.append(bspirit_root_path)
            os.environ["MAYA_SCRIPT_PATH"] = ';'.join(MAYA_SCRIPT_PATH)

        super().run(session, environment, context_oid)
        maya.mel.eval("BSpiritCorrectiveShape;")


BSpiritCorrectiveShape(get_toolbox_for(__file__))
