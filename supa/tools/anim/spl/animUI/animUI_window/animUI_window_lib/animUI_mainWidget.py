from PySide import QtGui

from animUI_window.animUI_utilities_lib.animUI_windowUtilities  import animUI_windowUtilities  as wut
from animUI_window.animUI_utilities_lib.animUI_variables        import animUI_variables        as var
from animUI_window.animUI_window_lib.animUI_animBarWidget       import animUI_animBarWidget    as animBarWid
from animUI_window.animUI_window_lib.animUI_closeWidget         import animUI_closeWidget      as closeWid
from animUI_window.animUI_window_lib.animUI_menuBarWidget       import animUI_menuBarWidget    as menuWid
from animUI_window.animUI_window_lib.animUI_photoWidget         import animUI_photoWidget      as photoWid
from animUI_window.animUI_window_lib.animUI_tweenWidget         import animUI_tweenWidget      as tweenWid
from animUI_window.animUI_window_lib.animUI_viewWidget          import animUI_viewWidget       as viewWid
from animUI_window.animUI_window_lib.animUI_viewFitBarWidget    import animUI_viewFitBarWidget as viewFit
from animUI_window.animUI_utilities_lib.animUI_generalUtilities import animUI_generalUtilities as gut
from animUI_window.animUI_utilities_lib.animUI_mayaUtilities    import animUI_mayaUtilities    as mut


## MAIN WINDOW

class animUI_mainWidget(QtGui.QWidget):
    def __init__(self, *args):
        self.parent    = args[0]
        self.title     = args[1]
        self.path_icon = var().path_iconDefault() + '/mainUtilities_icons'

        super(animUI_mainWidget, self).__init__(parent=self.parent)

        if self.title:
            self.setWindowTitle(self.title)

        ### VARIABLES
        self.actual_namespace = ''
        ### WIDGETS ###
        # MenuBar
        self.wid_menuBar     = menuWid(self)
        # Character Picture
        self.wid_photo       = photoWid(self)
        # Animation buttons
        self.wid_animBar     = animBarWid()
        # Model Editor => Maya
        self.wid_view        = viewWid(self)
        self.wid_view.setMinimumHeight(350)
        # ViewFit Button
        self.wid_viewFit     = viewFit(self)
        # Tween Machine
        self.wid_tween       = tweenWid()
        # Close button
        self.wid_close       = closeWid(self)

        ### DEFINE WIDGETS ###
        self.wid_menuBar.define_menuBar()
        self.wid_photo.define_mainLayout()
        self.wid_animBar.define_mainLayout()
        self.wid_viewFit.define_mainLayout()
        self.wid_tween.define_mainLayout()
        self.wid_close.define_mainLayout()

        ### SORT WIDGETS ###
        self.wid_photo.layout_main.addWidget(self.wid_animBar)
        self.wid_photo.layout_main.addWidget(self.wid_view)
        self.wid_photo.layout_main.addWidget(self.wid_viewFit)

        self.layout_main = wut().create_qvbLayout(0, [0,0,0,0])
        self.layout_main.addWidget(self.wid_menuBar)
        self.layout_main.addWidget(self.wid_photo)
        self.layout_main.addStretch(0)
        self.layout_main.addWidget(self.wid_tween)
        self.layout_main.addWidget(self.wid_close)

        self.setLayout(self.layout_main)


        ### COMMANDS ###
        self.wid_view.change_asset()
        self.wid_view.set_scene_asset()
        self.resize_widget()
        self.wid_menuBar.btn_config.clicked.connect(self.goto_editMode)
        self.wid_close.btn_frAll.clicked.connect(self.wid_view.canvas_frameAll)


        self.check_folder_models()

    def check_folder_models(self):
        project      = mut().get_project()
        path_project = var().path_modelShapes(project)
        path_spl     = var().path_spl_pref(project)

        if not gut().check_folderExists(path_project):
            gut().create_folder(path_project)

        if not gut().check_folderExists(path_spl):
            print 'Creating SPL PREFS folder for {0}'.format(project)
            gut().create_folder(path_spl)
            gut().create_folder(path_spl + '/Posing')
            gut().create_folder(path_spl + '/ANIM')

    def goto_editMode(self):
        '''
        :return:
        Passe le canvas en mode "Edit" pour modifier les shapes,
        ou en mode "Interactif", pour selectionner les shapes.
        '''
        btn_state   = self.wid_menuBar.btn_config.isChecked()
        wids_toLock = [self.wid_animBar, self.wid_photo.wid_left, self.wid_tween, self.wid_close, self.wid_menuBar.btn_char, self.wid_menuBar.btn_select]
        if btn_state:
            for wid in wids_toLock:
                wid.setDisabled(True)
            self.wid_menuBar.btn_config.setChecked(True)
            self.wid_view.canvas0.canvas.scene()._root.start_edit()
        else:
            parts    = (self.wid_menuBar.btn_char.text()).split('_')
            act_char = parts[0]
            if len(parts) > 1:
                act_char = '_'.join(parts[-1])
            filepath = var().path_modelShapesAsset(mut().get_project(), act_char)
            print 'filepath =', filepath
            if not gut().check_fileExists(filepath) and self.wid_view.canvas0.canvas.scene() != self.wid_view.canvas0.scene_Cust:
                '''
                On veut sortir du mode config:
                Si l'asset n'est pas enregistre dans le fichier animUI_files/animUI_model_char.py
                on l'enregistre dans le dictionnaire
                '''
                allow = self.wid_view.save_model('Cet asset n\'est pas dans la base de donnees.\nSauver ce model ?')
                if allow:
                    self.wid_menuBar.btn_config.setChecked(False)
                    self.wid_view.canvas0.canvas.scene()._root.stop_edit()
                else:
                    self.wid_menuBar.btn_config.setChecked(True)
            elif gut().check_fileExists(filepath) and self.wid_view.canvas0.canvas.scene() != self.wid_view.canvas0.scene_Cust:
                '''
                On clique sur le bouton "sauver":
                On doit confirmer l'enregistrement du model => ce qui ecrasera les donnees de l'asset actuel
                '''
                dial = wut().create_windowConfirm(self, 'Quitter le mode "edition" ?\nLe model ne sera pas sauve.')
                res  = dial.exec_()
                if res == dial.Accepted:
                    for wid in wids_toLock:
                        wid.setDisabled(False)
                    self.wid_menuBar.btn_config.setChecked(False)
                    self.wid_view.canvas0.canvas.scene()._root.stop_edit()
                else:
                    self.wid_menuBar.btn_config.setChecked(True)
            elif self.wid_view.canvas0.canvas.scene() == self.wid_view.canvas0.scene_Cust:
                '''
                Sur les scenes custom, on enregistre rien (pas maintenant)
                '''
                self.wid_view.canvas0.canvas.scene()._root.stop_edit()
            else:
                '''
                Si on choisi "Annuler" dans les popup dialog
                '''
                self.wid_menuBar.btn_config.setChecked(True)

        btn_state = self.wid_menuBar.btn_config.isChecked()
        '''
        Une fois le choix fait au dessus, on defini l'action a faire par la suite
        '''
        if btn_state:
            '''
            Si le bouton_config est checke, on active/reactive le mode edit
            '''
            wut().set_icon(self.wid_menuBar.btn_config, self.wid_menuBar.icon_ON)
            self.wid_view.wid_tool.setVisible(True)
            print 'go to Edit mode'
        else:
            '''
            Si le bouton_config n'est pas checke, on active le mode interactif
            '''
            wut().set_icon(self.wid_menuBar.btn_config, self.wid_menuBar.icon_OFF)
            self.wid_view.wid_tool.setVisible(False)
            self.wid_view.save_shapesCustom()

            # On ferme le dialog de modification de shapes s'il est ouvert
            children = self.wid_view.children()
            for child in children:
                if child.objectName() == 'animUI_ShapesCustom':
                    child.close()
                    break

            for wid in wids_toLock:
                wid.setDisabled(False)

            print 'go to Interactive mode'

        self.resize_widget()

    def parent_height(self):
        height = 25 + 2 + wut().get_widHeight(self.wid_close) + 2
        if self.wid_tween.isVisible():
            height = height + wut().get_widHeight(self.wid_tween) + 2
        return height

    def resize_widget(self):
        s    = self.size()
        newH = s.height() - self.parent_height()
        self.wid_photo.resize(s.width(), newH)

    def resizeEvent(self, event):
        self.resize_widget()