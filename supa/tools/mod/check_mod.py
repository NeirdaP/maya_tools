from supa.tools import get_toolbox_for
import logging
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class CheckMod(AMTool):
    """
    <p><h3>
    Rig a selected camera, or create a new one<br>and rig it.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(CheckMod, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "check"

    def color(self):
        return 0, 220, 240

    def run(self, session, environment, context_oid):
        super(CheckMod, self).run(session, environment, context_oid)
        from smks_core.utils.pipe import sanity_check, tools
        # reload(rig_cam_ui)
        checker_instance = sanity_check.CheckMod(
            bksn_name=tools.get_bksn_name())
        state = checker_instance.state
        results = checker_instance.results
        BALISE = '-' * 80
        for info in (BALISE, 'CheckMod', BALISE, 'state: {}'.format(state)):
            logging.info(info)
        logging.info('results:')
        for result in results:
            logging.info('{}- {}'.format(' ' * 4, result))
        logging.info('{}'.format(BALISE))


CheckMod(get_toolbox_for(__file__))
