from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMMELTool


class SelectHomonyms(AMMELTool):
    """
    <p><h3>
    Select Homonyms.
    </h3></p><br>
    """

    def __init__(self, toolbox):
        super(SelectHomonyms, self).__init__(toolbox)

    def title(self):
        return "Select Homonyms"

    def icon(self):
        return "homonyms"

    def color(self):
        return 60, 255, 255

    def get_mel_file(self):
        return "am/amCleanObject.mel"

    def run(self, session, environment, context_oid):
        import maya.mel as mel

        super(SelectHomonyms, self).run(session, environment, context_oid)
        mel.eval(
            """
            string $object[] = `ls -tr -sn`;
            for ($each in $object){
                string $buffer[];
                tokenize $each "|" $buffer;
                int $item = (size($buffer)-1);
                int $count = stringArrayCount($buffer[$item], $object);
                if($count != 1){
                    select -add $each;
                }
            }
            """
        )


SelectHomonyms(get_toolbox_for(__file__))
