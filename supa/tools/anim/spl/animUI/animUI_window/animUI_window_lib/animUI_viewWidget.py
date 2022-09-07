from qtpy import QtGui, QtCore, QtWidgets

import maya.cmds as cmds
import maya.mel as mel


from ..animUI_utilities_lib.animUI_windowUtilities  import animUI_windowUtilities  as wut
from ..animUI_utilities_lib.animUI_variables        import animUI_variables        as var
from ..animUI_utilities_lib.animUI_generalUtilities import animUI_generalUtilities as gut
from ..animUI_utilities_lib.animUI_mayaUtilities    import animUI_mayaUtilities    as mut
from ..animUI_utilities_lib.animUI_shapes_lib.animUI_shapes_model  import animUI_MyModel
from ..animUI_utilities_lib.animUI_shapes_lib.animUI_shapes_canvas import animUI_MyCanvasWidget


class animUI_viewWidget(QtWidgets.QWidget):
    def __init__(self, *args):
        '''
        Widget de la vue des shapes
        -> mode shapes setup ou custom + option pour modifier la disposition des shapes
        :param args:
        parent du widget ==> le main widget
        '''
        self.wid_main    = args[0]

        self.path_files  = var().path_mainFolder()  + '/animUI_files'
        self.path_icon   = var().path_iconDefault() + '/mainUtilities_icons'
        self.ns_animui   = 'ANIM_UI'
        self.name_container = 'shapes_container'
        self.attr_model  = 'custom_shapes'

        super(animUI_viewWidget, self).__init__()
        self.layout_main = wut().create_qvbLayoutWParent(0, [0,0,0,0], self)
        # -------
        self.wid_tool    = QtWidgets.QWidget()
        self.wid_tool.setFixedHeight(25)
        self.wid_tool.setVisible(False)
        color = QtGui.QColor(180, 90, 90)
        self.wid_tool.setStyleSheet("QWidget { background-color: %s }" % color.name())

        self.layout_tool = QtWidgets.QHBoxLayout(self.wid_tool)
        self.layout_tool.setContentsMargins(0, 0, 0, 0)
        self.layout_tool.setSpacing(0)
        self.btn_addSh   = wut().create_toolIconButton('', 25, 25, self.path_icon + '/animUI_mu_addCustShapes_pic.png')
        self.btn_clrSh   = wut().create_toolIconButton('', 25, 25, self.path_icon + '/animUI_mu_clearShapes_pic.png')
        self.btn_save    = wut().create_toolIconButton('', 25, 25, self.path_icon + '/animUI_mu_saveCustShapes_pic.png')
        self.layout_tool.addWidget(self.btn_addSh)
        self.layout_tool.addWidget(self.btn_clrSh)
        self.layout_tool.addWidget(self.btn_save)
        # -------
        self.canvas0     = animUI_MyCanvasWidget(self.wid_main)
        self.myModel     = animUI_MyModel()
        self.myModel.set_canvas(self.canvas0)
        # -------
        self.layout_canv = QtWidgets.QHBoxLayout()
        self.layout_canv.setContentsMargins(0,0,0,0)
        self.wid_canvas  = QtWidgets.QWidget()
        self.wid_canvas.setLayout(self.layout_canv)
        self.btn_setup   = wut().create_buttonViewCustom({'label': 'SETUP',  'width': 80, 'height': 25, 'flat': True, 'checkable': True, 'setChecked': True})
        self.btn_custom  = wut().create_buttonViewCustom({'label': 'CUSTOM', 'width': 80, 'height': 25, 'flat': True, 'checkable': True, 'setChecked': False})
        self.layout_canv.addWidget(self.btn_setup,  0, QtCore.Qt.AlignLeft)
        self.layout_canv.addWidget(self.btn_custom, 1, QtCore.Qt.AlignLeft)
        self.layout_canv.addWidget(self.wid_tool, 0, QtCore.Qt.AlignRight)
        # -------
        self.layout_main.addWidget(self.wid_canvas)
        self.layout_main.addWidget(self.canvas0)
        # -------
        # Commands
        self.btn_setup.clicked.connect(self.set_canvasSetup)
        self.btn_custom.clicked.connect(self.set_canvasCustom)
        self.btn_addSh.clicked.connect(self.call_custDial)
        self.btn_clrSh.clicked.connect(self.canvas0.canvas.scene().clear)
        self.btn_save.clicked.connect(lambda: self.save_model('Sauver ce model ?'))

        self.set_btnCheck('setup')
        self.load_shapesCustom()

    def get_ns(self):
        '''
        :return:
        Return le ns entier a partir du text du btn_char
        '''
        ns = ':'.join(['CHARS', self.wid_main.wid_menuBar.btn_char.text(), 'ForAnim'])
        return ns

    def get_asset(self):
        '''
        :return:
        Return le nom de l'asset a partir du text du btn_char
        '''
        asset = self.wid_main.wid_menuBar.btn_char.text().split(':')[0]
        return asset

    def canvas_frameAll(self):
        '''
        :return:
        Zoom sur la globalite des shapes du canvas
        '''
        self.canvas0.canvas.frame_all()

    def set_btnCheck(self, mode):
        '''
        :param mode:
        mode = bouton active entre btn_setup, btn_mia, btn_cust
        :return:
        En fonction du bouton active, desactiver les autres, et hider les boutons self.btn_addSh, self.btn_save
        '''
        d_btn      = {'setup': [self.btn_custom], 'custom': [self.btn_setup]}
        c_btn      = {'setup': {self.btn_addSh:1, self.btn_clrSh:0, self.btn_save:1}, 'custom': {self.btn_addSh:1, self.btn_clrSh:1, self.btn_save:0}}

        to_uncheck = d_btn[mode]
        to_uncheck[0].setChecked(False)
        to_hide    = c_btn[mode]
        list(to_hide.keys())[0].setVisible(to_hide[list(to_hide.keys())[0]])
        list(to_hide.keys())[1].setVisible(to_hide[list(to_hide.keys())[1]])
        list(to_hide.keys())[2].setVisible(to_hide[list(to_hide.keys())[2]])

        if self.wid_main.wid_menuBar.btn_config.isChecked():
            self.canvas0.canvas.scene()._root.start_edit()
        else:
            self.canvas0.canvas.scene()._root.stop_edit()

    def set_canvasSetup(self):
        '''
        :return:
        Activation du bouton_setup
        '''
        self.btn_setup.setChecked(True)
        self.set_btnCheck('setup')
        self.change_asset()
        self.canvas_frameAll()

    def set_canvasCustom(self):
        '''
        :return:
        Activation du bouton_custom
        '''
        self.canvas0.canvas.setScene(self.canvas0.all_scenes['scene_custom'])
        self.btn_custom.setChecked(True)
        self.set_btnCheck('custom')
        self.canvas_frameAll()

    def set_scene_asset(self):
        '''
        :return:
        A chaque changement d'asset, depuis le bouton_char, set l'argument "asset" de la scene "setup".
        Cela revient a setter le namespace que doivent utiliser les shapes.
        '''
        for i,e in enumerate (self.canvas0.all_scenes.keys()):
            sceneUpdate = self.canvas0.all_scenes[e]
            sceneUpdate.set_asset(self.wid_main.actual_namespace)

    def get_model(self, scene):
        '''
        :param scene:
        Widget scene
        :return:
        Return la composition de la scene sous form de string
        '''
        return scene.dump_to_string()

    # SCENES
    # Setup shapes
    def change_asset(self, asset=None, loadFrom=None):
        '''
        :return:
        Cree une scene_setup correspondante a l'asset charge depuis le bouton_char.
        Si la scene a deja ete cree, le canvas va se caler sur cette scene.
        Si l'asset est enregistre dans le fichier "animUI_files/animUI_model_char.py", charge les parametres pour composer la scene.
        Sinon, cree les shapes proceduralement.
        '''
        scene_actual =  self.canvas0.canvas.scene()
        if asset is None:
            asset = self.get_asset()

        if self.btn_custom.isChecked() and self.canvas0.canvas.scene() == self.canvas0.scene_Cust:
            self.canvas0.scene_Cust.set_asset(self.wid_main.wid_menuBar.btn_char.text())
        else:
            change_to    = 'scene_' + asset
            if not scene_actual == change_to:
                if not change_to in list(self.canvas0.all_scenes.keys()):
                    self.canvas0.create_scene(asset)
                    if loadFrom is None:
                        self.create_model(asset)
                    else:
                        self.load_modelFromFile(self.get_fileToUse(asset))
                    self.canvas0.canvas.scene()._root.stop_edit()
                self.canvas0.canvas.setScene(self.canvas0.all_scenes[change_to])
                self.canvas0.canvas.scene().set_asset(self.wid_main.actual_namespace)

        if self.wid_main.wid_menuBar.btn_config.isChecked():
            self.canvas0.canvas.scene()._root.start_edit()
            self.canvas0.canvas.scene().set_allow_menu(0)
        else:
            self.canvas0.canvas.scene()._root.stop_edit()
            self.canvas0.canvas.scene().set_allow_menu(1)


    def create_model(self, asset):
        '''
        :param asset:
        Nom de l'asset
        :return:
        Cree des shapes correspondantes a l'asset charge depuis le bouton_char
        '''
        children_root = self.canvas0.canvas.scene()._root.control_items()
        scene         = self.canvas0.canvas.scene()
        file_toUse    = self.get_fileToUse(asset)
        if not children_root:
            if gut().check_fileExists(file_toUse):
                self.load_modelFromFile(file_toUse)
                self.canvas0.canvas.scene()._root.start_edit()
                print('#\n# Loading Model Shapes from  ', file_toUse)
            else:
                self.myModel.create_asset(scene)

                cmds.warning(asset + ' is not registered in model database.')

        else:
            wut().create_windowError(self, 'Il y a deja un model present dans la scene.\n\nAppelle a l\'aide bisous.')

    def load_modelFromFile(self, filepath):
        print('Loading Model from ', filepath)
        self.canvas0.canvas.scene().load_file(filepath)
        self.myModel.create_missing_shapes(self.canvas0.canvas.scene(), self.myModel.get_body_controllers())

    def get_fileToUse(self, asset):
        file_asset = var().path_modelShapesAsset(mut().get_project(), asset)
        file_user  = var().path_modelShapesAssetUser(mut().get_project(), asset, gut().get_user())
        file_toUse = ''
        if gut().check_fileExists(file_user):
            file_toUse = file_user
        else:
            file_toUse = file_asset
        return  file_toUse

    def get_fileToCreate(self, asset):
        file_asset = var().path_modelShapesAsset(mut().get_project(), asset)
        file_user  = var().path_modelShapesAssetUser(mut().get_project(), asset, gut().get_user())
        file_toUse = ''
        if not gut().check_fileExists(file_asset):
            file_toUse = file_asset
        else:
            file_toUse = file_user
        return file_toUse

    def save_model(self, lbl):
        '''
        :param lbl:
        Message a afficher
        :return:
        Ouvre un dialog de confirmation pour sauver un model de shape, d'un asset
        '''
        asset = self.get_asset()
        path  = self.get_fileToCreate(asset)
        dial  = animUI_modelCreateDial(self, lbl, asset, gut().check_fileExists(var().path_modelShapesAsset(mut().get_project(), asset)))
        res   = dial.exec_()

        if res == dial.Accepted:
            self.canvas0.canvas.scene().dump_to_file(path)
            print('Saving Model Shapes to  :  {0}'.format(path))
            dial.deleteLater()
            return True
        else:
            dial.deleteLater()
            return False

    # Custom shapes
    def call_custDial(self):
        '''
        :return:
        Ouvre le dialog pour creer des shapes custom
        '''
        dial = animUI_shapesCustomDial(self)
        dial.show()

    def create_shapesCustom(self, list_objects, parent_grp):
        '''
        :param list_objects:
        Liste des objects selectionnes
        :param parent_grp:
        Parent auquel il faut parente les shapes de ces objets
        :return:
        Cree des shapes correspondantes au objets selectionnees dans la scene maya. Que ce soit des controleurs d'anim ou autre objet.
        Le parent est soit la scene (du canvas), soit un grp defini dans la petite interface dediee a la creation de shapes custom.
        '''
        scene  = self.canvas0.canvas.scene()
        parent = scene
        is_grp = 0
        chldn  = scene._root.childItems()
        lChld  = [y._control_id for y in chldn]

        if parent_grp:
            if not parent_grp in chldn:
                grp    = self.myModel.create_customGrp(parent, parent_grp + '_grp', parent_grp, lChld)
                parent = grp
            else:
                parent = parent_grp

            is_grp = 1

            try:
                chldn  = parent._child_controls()
                lChld = [y._control_id for y in chldn]
            except:
                chldn, lChld = [], []

        if list_objects:
            self.myModel.create_customGrpCtrl(parent, is_grp, list_objects, lChld)

        self.canvas0.canvas.scene()._root.start_edit()
        self.canvas_frameAll()

    def save_shapesCustom(self):
        '''
        :return:
        Les shapes custom sont sauver a chaque fois qu'on sort du mode "Edit".
        Ces informations sont enregistrees dans un dagContainer de maya.
        De cette maniere, ces infos seront gardees a la prochaine ouverture de la scene maya.
        '''
        container= '{0}:{1}'.format(self.ns_animui, self.name_container)
        obj_attr = '{0}.{1}'.format(container, self.attr_model)
        model    = self.get_model(self.canvas0.all_scenes['scene_custom'])

        if not cmds.objExists(self.name_container):
            cmds.select(cl=True)
            if not cmds.namespace(ex=self.ns_animui):
                cmds.namespace(add=self.ns_animui)
            cmds.namespace(set=self.ns_animui)
            if not cmds.objExists(self.name_container):
                cmds.shadingNode("dagContainer", asUtility=True, n=self.name_container)
            cmds.namespace(set=':')

            cmds.select(container, r=True)
            mel.eval('doHideInOutliner 1 ;')
            cmds.select(cl=True)

        if not cmds.objExists(obj_attr):
            cmds.addAttr(container, ln=self.attr_model, dt='string')

        cmds.setAttr(obj_attr, model, type='string')

    def load_shapesCustom(self):
        '''
        :return:
        Si dans la scene maya, existe un dagContainer nomme "ANIM_UI:shapes_container.custom_shapes",
        charge les infos pour composer la scene_custom
        '''
        obj_attr = '{0}:{1}.{2}'.format(self.ns_animui, self.name_container, self.attr_model)
        if cmds.objExists(obj_attr):
            model = cmds.getAttr(obj_attr)
            self.canvas0.all_scenes['scene_custom'].load_string(model)

    # EVENT
    def resizeEvent(self, event):
        '''
        :param event:
        event
        :return:
        Si l'UI de creation de shapes custom est ouverte, resize cette UI avec le dialog principal
        '''
        children = self.children()
        for child in children:
            if child.objectName() == 'animUI_ShapesCustom':
                child.move_position()
                break



class animUI_modelCreateDial(QtWidgets.QDialog):
    def __init__(self, *args):
        self.parent = args[0]
        self.lbl    = args[1]
        self.asset  = args[2]
        self.mainEx = args[3]
        self.user   = gut().get_user()
        super(animUI_modelCreateDial, self).__init__(parent = self.parent)
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        ref = self.parent.canvas0.mapToGlobal(self.parent.canvas0.pos())
        self.move(ref.x() + 50, ref.y() + 50)

        self.layout_main  = wut().create_qvbLayoutWParent(10, [10,10,10,20], self)

        self.layout_close = QtWidgets.QHBoxLayout()
        self.btn_confirm  = QtWidgets.QPushButton('OK')
        self.btn_cancel   = QtWidgets.QPushButton('Cancel')
        self.layout_close.addWidget(self.btn_confirm)
        self.layout_close.addWidget(self.btn_cancel)

        if self.user in var().name_wonderUsers():
            layout_choice = QtWidgets.QHBoxLayout()
            lbl_choice    = QtWidgets.QLabel('Sauver "' + self.asset + '"  en tant que ')
            btn_choice    = wut().create_toolButton('', 120, 25)
            layout_choice.addWidget(lbl_choice)
            layout_choice.addWidget(btn_choice)
            menu          = wut().add_menuToBtn(btn_choice)
            menu.addAction('main', lambda : self.change_choice(btn_choice, 'main'))
            if self.mainEx:
                menu.addAction(self.user, lambda : self.change_choice(btn_choice, self.user))
                self.change_choice(btn_choice, self.user)
            else:
                self.change_choice(btn_choice, 'main')
            self.layout_main.addLayout(layout_choice)
            self.btn_confirm.clicked.connect(lambda : self.save_fileByWonder(btn_choice))

        else:
            lbl_main = QtWidgets.QLabel(self.lbl)
            lbl_main.setAlignment(QtCore.Qt.AlignCenter)
            self.layout_main.addWidget(lbl_main)
            self.btn_confirm.clicked.connect(self.save_filePeasants)

        self.layout_main.addLayout(self.layout_close)


        self.btn_cancel.clicked.connect(self.close)

    def save_fileByWonder(self, btn):
        file_toSave = ''
        if btn.text() == 'main':
            file_toSave = var().path_modelShapesAsset(mut().get_project(), self.asset)
        else:
            file_toSave = var().path_modelShapesAssetUser(mut().get_project(), self.asset, self.user)
        print('Saving file to', file_toSave)
        self.accept()

    def change_choice(self, btn, lbl):
        btn.setText(lbl)

    def save_filePeasants(self):
        file_asset = var().path_modelShapesAsset(mut().get_project(), self.asset)
        file_user  = var().path_modelShapesAssetUser(mut().get_project(), self.asset, gut().get_user())
        file_toUse = ''
        if not gut().check_fileExists(file_asset):
            file_toUse = file_asset
        else:
            file_toUse = file_user
        print('Saving peasant\'s file to', file_toUse)
        self.accept()


class animUI_shapesCustomDial(QtWidgets.QDialog):
    def __init__(self, *args):
        '''
        Fenetre de la creation des custom shapes
        :param args:
        parent du dialog
        '''
        self.parent   = args[0]
        self.toolName = 'animUI_ShapesCustom'

        self.get_children()
        super(animUI_shapesCustomDial, self).__init__(self.parent)
        self.setObjectName(self.toolName)
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint|QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        color = QtGui.QColor(150, 150, 150)
        self.setStyleSheet("QWidget { background-color: %s; color:black }" % color.name())

        self.layout_main = wut().create_qvbLayoutWParent(20, [10,10,10,10], self)

        # Create shapes
        self.lbl_selMain = QtWidgets.QLabel('Creer des shapes pour les objets suivant ?')
        self.lbl_sel     = QtWidgets.QLabel()
        wut().define_font(self.lbl_sel, 12)
        self.scroll_rel  = wut().set_scrollWid(self.lbl_sel)
        self.btn_reload  = QtWidgets.QPushButton('Rafraichir la Selection')
        wut().set_buttonBKGColor(self.btn_reload, [70,70,70], 'white')
        self.lbl_selMain.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_sel.setAlignment(QtCore.Qt.AlignCenter)
        # Add groupe
        self.layout_Agrp = QtWidgets.QHBoxLayout()
        self.lbl_Agrp    = wut().create_labelSized('Ajouter un groupe', 120, 25)
        self.le_Agrp     = QtWidgets.QLineEdit()
        self.lbl_Agrp.setAlignment(QtCore.Qt.AlignCenter)
        wut().set_buttonBKGColor(self.le_Agrp, [160, 160, 160], 'black')
        self.layout_Agrp.addWidget(self.lbl_Agrp)
        self.layout_Agrp.addWidget(self.le_Agrp)
        # Confirm
        self.layout_scnd = QtWidgets.QHBoxLayout()
        self.btn_create  = QtWidgets.QPushButton('Creer')
        self.btn_cancel  = QtWidgets.QPushButton('Annuler')
        wut().set_buttonBKGColor(self.btn_create, [70, 70, 70], 'white')
        wut().set_buttonBKGColor(self.btn_cancel, [70, 70, 70], 'white')
        self.layout_scnd.addWidget(self.btn_create)
        self.layout_scnd.addWidget(self.btn_cancel)
        # Sorting
        self.layout_main.addWidget(self.lbl_selMain)
        self.layout_main.addWidget(self.scroll_rel)
        self.layout_main.addLayout(self.layout_Agrp)
        self.layout_main.addWidget(self.btn_reload)
        self.layout_main.addLayout(self.layout_scnd)

        # Commands
        self.btn_reload.clicked.connect(self.get_selection)
        self.btn_create.clicked.connect(self.set_objectToCreate)
        self.btn_cancel.clicked.connect(self.close)

        self.get_selection()
        self.move_position()
        self.disable_selection()
        self.animation()

    def get_selection(self):
        '''
        :return:
        Charge les objets selectionnes dans l'interface
        '''
        # todo : ne pas charge les shapes qui existent deja
        sel  = cmds.ls(sl=True)
        if sel:
            text = '\n'.join(sel)
            self.lbl_sel.setText(text)
        else:
            self.lbl_sel.setText('')

    def get_objects(self):
        '''
        :return:
        Return tous les noms des shapes a creer
        '''
        text    = self.lbl_sel.text()
        objects = []
        if text:
            objects = text.split('\n')

        return objects

    def disable_selection(self):
        '''
        :return:
        Desactive les widgets qui retournent la selection des objets maya
        '''
        if self.parent.btn_setup.isChecked():
            self.lbl_sel.setText('')
            self.scroll_rel.setDisabled(True)
            self.btn_reload.setDisabled(True)
            color = QtGui.QColor(150, 150, 150)
            self.btn_reload.setStyleSheet("QWidget { background-color: %s; color:darkGray }" % color.name())
        else:
            self.scroll_rel.setDisabled(False)
            self.btn_reload.setDisabled(False)
            color = QtGui.QColor(70, 70, 70)
            self.btn_reload.setStyleSheet("QWidget { background-color: %s; color:white }" % color.name())

    def set_objectToCreate(self):
        '''
        :return:
        Lance la procedure de creation des shapes custom
        '''
        parent_grp = self.le_Agrp.text()
        self.parent.create_shapesCustom(self.get_objects(), parent_grp)
        self.close()

    def move_position(self):
        '''
        :return:
        Deplace l'UI et la scale de pour qu'elle soit toujours placee sur le canvas, a la largeur du canvas
        '''
        ref   = self.parent.canvas0.mapToGlobal(self.parent.canvas0.pos())
        self.move(ref.x()+2, ref.y()-23)
        sizeP = self.parent.canvas0.size()
        sizeS = self.size()
        self.resize(sizeP.width()-4, sizeS.height())

    def get_children(self):
        '''
        :return:
        Il ne peut y avoir qu'une UI de creation de shapes custom
        '''
        children = self.parent.children()
        for child in children:
            if child.objectName() == self.toolName:
                child.close()
                break

    def animation(self):
        '''
        :return:
        Animation a l'ouverture de l'UI
        '''
        ref = self.parent.canvas0.mapToGlobal(self.parent.canvas0.pos())
        x   = ref.x()+2
        y   = ref.y()-23
        sizeP = self.parent.canvas0.size()
        sizeS = self.size()

        duration = 200

        anim = QtCore.QPropertyAnimation(self, "geometry")
        anim.setDuration(duration)
        anim.setStartValue(QtCore.QRect(x, ref.y() - 100, sizeP.width() - 4,sizeS.height()))
        anim.setEndValue(QtCore.QRect(x, y, sizeP.width() - 4, sizeS.height()))

        anim_vis = QtCore.QPropertyAnimation(self, "windowOpacity")
        anim_vis.setDuration(duration+100)
        anim_vis.setStartValue(0.0)
        anim_vis.setEndValue(1.0)

        anim_grp = QtCore.QParallelAnimationGroup()
        anim_grp.addAnimation(anim)
        anim_grp.addAnimation(anim_vis)

        anim_grp.start(QtCore.QAbstractAnimation.DeleteWhenStopped)

        self.anim = anim_grp