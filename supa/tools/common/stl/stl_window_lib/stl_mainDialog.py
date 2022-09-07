from qtpy import QtCore, QtGui, QtWidgets

from stl_window_lib.stl_probability import stl_probability as prob
from stl_window_lib.stl_generalUtilities import stl_generalUtilities as gut
from stl_window_lib.stl_gifWidget import label_movie as lblM
from stl_window_lib.stl_countUse import stl_countUse as countUse

class stl_mainDialog(QtWidgets.QDialog):
    toolName = 'spread_the_love_dial'
    def __init__(self, parent, path):
        self.path = path
        self.path_files = self.path + '/stl_files_lib'
        self.path_user  = self.path + '/stl_user_lib/' + gut().get_user() + '_useCount.json'

        super(stl_mainDialog, self).__init__(parent)

        self.setObjectName(self.__class__.toolName)
        self.setWindowTitle("SPREAD THE LOVE")
        self.width, self.height = 300, 200
        self.setMinimumSize(self.width,self.height)
        self.setMaximumSize(400,400)
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        self.layout_main = QtWidgets.QVBoxLayout()
        self.layout_main.setContentsMargins(5,10,5,5)

        self.label_wid   = QtWidgets.QLabel()
        self.label_wid.setAlignment(QtCore.Qt.AlignCenter)
        self.label_wid.setWordWrap(True)
        self.label_wid.setMinimumHeight(self.height - 40)

        self.layout_btn  = QtWidgets.QHBoxLayout()
        self.btn_ok      = QtWidgets.QPushButton('OK')
        self.btn_ok.setFixedSize(60, 30)
        self.layout_btn.addWidget(self.btn_ok)

        self.layout_main.addWidget(self.label_wid)
        self.layout_main.addStretch(0)
        self.layout_main.addLayout(self.layout_btn)

        self.setLayout(self.layout_main)

        self.btn_ok.clicked.connect(self.close)

        self.define_widType()

    def define_widType(self):
        gut().check_fileExists(self.path_user)

        fileType = prob().define_fileType()
        emotType = prob().define_emotion()
        path     = ''
        count    = countUse().read_userData()


        if count:
            if fileType == 'text':
                path = self.path_files + '/text/text_library.json'
                self.define_text(path, emotType)
            elif fileType == 'meme':
                path = self.path_files + '/meme/' + emotType
                self.define_meme(path)
            elif fileType == 'gif':
                path = self.path_files + '/gif/' + emotType
                self.define_gif(path)
        else:
            self.label_wid.setText('STOP procrastinating !\n\nStart working.')
            gut().set_font(self.label_wid, 20)

    def define_text(self, path, emot):
        data       = gut().read_JsonText(path)
        list_quote = data[emot]
        choice     = prob().define_randChoice(len(list_quote))
        quote      = list_quote[choice]

        self.label_wid.setText(quote)

    def define_meme(self, path):
        all_files = gut().get_allFiles(path)
        if 'Thumbs.db' in all_files:
            all_files.remove('Thumbs.db')
        choice    = prob().define_randChoice(len(all_files))
        picture   = all_files[choice]
        path_pic  = path + '/' + picture
        size_lbl  = self.label_wid.size()
        print(path_pic)

        self.label_wid.setPixmap(QtGui.QPixmap(path_pic).scaled(size_lbl, QtCore.Qt.KeepAspectRatio))
        self.label_wid.setScaledContents(True)

    def define_gif(self, path):
        all_files = gut().get_allFiles(path)
        choice    = prob().define_randChoice(len(all_files))
        picture   = all_files[choice]
        path_pic  = path + '/' + picture
        wid_movie = lblM(self.label_wid, path_pic)
        print(path_pic)