from maya_tools.supa.tools import RunMELTool, get_toolbox_for


class FileTextureManager(RunMELTool):
    """
    <h3>File Texture Manager</h3>
    <h5>DESCRIPTION</h5>
    <p>
    File Texture Manager works on Windows/IRIX/Linux/MAC, manages file textures in a handy way.
    FTM's basic functions:
    </p>
    <ol>
    <li>Analyse scene file textures and give texture existence report.</li>
    <li>Copy or move the original texture files to user defined path (customizable).</li>
    <li>Update file textures' path info.</li>
    <li>Handle path strings. eg. replace string, add prefix, append suffix...</li>
    </ol>

    <p>FTM's extra fuctions:</p>
    <ol>
    <li>Substitute file texture's path root string. eg. redirecting sourceiamges...</li>
    <li>Setup/Cancel BOT for file textures according to their resolution.</li>
    <li>Filter type batch set.</li>
    <li>Texture file format conversion.</li>
    </ol>
        <h5>USAGE</h5>
    <p>
    Put the script in your scripts folder then start Maya. Type
    and execute	"FileTextureManager" in command line or Script
        Editor, an UI window will appear. Then follow the help in the UI
    window to finish your job. Have fun!
    </p>
    <h5>AUTHORS</h5>
    <p>
     Crow Yeh - crow@citiz.net
     All Rights Reserved .
     </p>
    <h5>VERSION</h5>
    """

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__),
                            "FileTextureManager.mel")

    def title(self):
        return "TXT Mng"

    def color(self):
        return 255, 157, 165

    def icon(self):
        return "tx_manager"


FileTextureManager(get_toolbox_for(__file__))

