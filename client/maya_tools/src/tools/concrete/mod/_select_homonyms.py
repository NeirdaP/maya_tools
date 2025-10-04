from maya_tools.src.tools.abstract.am_tool import AMMELTool


class SelectHomonymsTool(AMMELTool):
    """
    <p><h3>
    Select Homonyms.
    </h3></p><br>
    """
    _icon_name = "homonyms"

    def title(self):
        return "Select Homonyms"

    def color(self):
        return self.ToolColor.TEAL

    def get_mel_file(self):
        return "am/amCleanObject.mel"

    def run(self):
        import maya.mel as mel

        super().run()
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
