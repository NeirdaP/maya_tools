from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool



class Actorize(AMTool):
    '''
        Actorize Selected items
    '''
    def __init__(self, toolbox):
        super(Actorize, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "actor"

    def color(self):
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        super(Actorize, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.rigging import actor
        reload(actor)
        actor.actorize_selection()
        print "Done"


Actorize(get_toolbox_for(__file__))
