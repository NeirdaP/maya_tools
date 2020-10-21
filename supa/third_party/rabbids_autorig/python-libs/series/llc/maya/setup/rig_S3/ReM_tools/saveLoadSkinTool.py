__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_gui, ReM_lib
import os
import json
import maya.cmds as mc
import maya.mel as mel
from PySide2.QtCore import Qt


root = os.path.dirname(__file__).replace('\\', '/')
ui_file = os.path.join(root + '/', 'ui/saveLoadSkinTool.ui')
form_class, base_class = ReM_gui.load_ui(ui_file)


class SaveLoadSkinTool(form_class, base_class):
            
    def __init__(self, parent=ReM_gui.getMayaWindow(), *args):

        # run ui
        super(SaveLoadSkinTool, self).__init__(parent)
        self.setWindowFlags(Qt.Window)
        self.setupUi(self)

        # init
        self.skin_path = ''

        # connect buttons
        self.btn_path.clicked.connect(self.set_path)
        self.btn_save.clicked.connect(self.save_skin)

        # ReM_gui.TreeWidgetItem(self.tree_files, ['text', 'toto'], ['text', 'titi'])
        # tree.add_item()

    def set_path(self):
        self.skin_path = str(mc.fileDialog2(cap='Skin Path', ff='wght', fm=3)[0])
        self.txt_path.setText(self.skin_path)
        self.populate_lv()

    @staticmethod
    def check_file(f):
        if not os.path.isfile(f):
            name = f.split('/')[-1]
            ReM_gui.setLineInfo('[ReM_saveLoadSkinTool] --- ' + name + ' does not exist')
            return False
        else:
            return True

    @staticmethod
    def overwrite_file(f):
        if os.path.isfile(f):
            name = f.split('/')[-1]
            message = name + ': File exist, overwrite ???'
            result = mc.confirmDialog(t='Overwrite', m=message, b=['Yes', 'No'], db='Yes', cb='No', ds='No')
            if result == 'Yes':
                return True
            else:
                return False
        else:
            return True

    @staticmethod
    def write_file(f, data):
        f = open(f, 'w')
        if isinstance(data, dict):
            res = []
            for ix in sorted(data, key=lambda x: str(x)):
                temp = ' ' * 4 + json.dumps(ix, ensure_ascii=False) + ': '
                temp += json.dumps(data[ix], ensure_ascii=False)
                res.append(temp)
            data = '{\n' + ',\n'.join(res) + '\n}'
        else:
            data = json.dumps(data, ensure_ascii=False)
        f.write(data)
        f.close()

    def populate_tree(self):
        for f in os.listdir(self.skin_path):
            if f.endswith(".wght"):
                tree_item = ReM_gui.TreeWidgetItem(self.tree_files)
                tree_item.add_text(1, 'toto')

    def save_skin(self):
        """ save skin """
        # check path
        if not self.skin_path:
            ReM_gui.setLineInfo(self.line_info, 'Please choose a path', c='yellow')
            return
        # loop in selection
        selection = mc.ls(sl=True)
        for sel in selection:
            # get skin
            skin = mel.eval('findRelatedSkinCluster ' + sel)
            if not skin:
                ReM_gui.setLineInfo(self.line_info, 'No skin founded', c='yellow')
                return
            skin = ReM_lib.SkinCluster(skin)
            # set file
            skin_file = self.skin_path + '/' + skin.geometry + '.wght'
            if self.overwrite_file(skin_file):
                data = {'name': skin.name,
                        'geometry': skin.geometry,
                        'influences': skin.influences,
                        'influencesId': skin.influencesId,
                        'weights': skin.weights}
                self.write_file(skin_file, data)
