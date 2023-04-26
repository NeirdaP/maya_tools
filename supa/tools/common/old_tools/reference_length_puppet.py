"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ReferenceLengthPuppet(AMTool):
    """
    <p><h3>Ref Manager</h3></p>

    Provides Tools to manage reference properties and easily switch assets.
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(ReferenceLengthPuppet, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Length Puppet'

    def icon(self):
        """Tool Icon."""
        return "puppet"

    def color(self):
        """Label Color."""
        return self.get_color('green')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(ReferenceLengthPuppet, self).run(
            session, environment, context_oid)
        try:
            from smks_core.pipe import asset_size_tools
            asset_size_tools.manage_length_puppet()
            print("Done")
        except Exception as e:
            import traceback
            traceback.print_exc()
            raise e


ReferenceLengthPuppet(get_toolbox_for(__file__))
