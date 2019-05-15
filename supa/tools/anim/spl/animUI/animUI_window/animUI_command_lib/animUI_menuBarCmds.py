from animUI_window.animUI_utilities_lib.animUI_windowUtilities  import animUI_windowUtilities  as wut
from animUI_window.animUI_window_lib.animUI_allModel_dialog     import animUI_allModel_dialog
from animUI_window.animUI_utilities_lib.animUI_mayaUtilities    import animUI_mayaUtilities    as mut
from animUI_window.animUI_utilities_lib.animUI_generalUtilities import animUI_generalUtilities as gut
from animUI_window.animUI_utilities_lib.animUI_variables        import animUI_variables        as var
from animUI_window.animUI_command_lib.animUI_btnCmds            import animUI_btnCmds          as bCmds

class animUI_menuBarCmds:
    def fill_menuPref(self, wid_main, menu):
        cBox_animBar = wid_main.wid_menuBar.cBox_animBar
        cBox_viewFBar= wid_main.wid_menuBar.cBox_viewFBar
        cBox_tween   = wid_main.wid_menuBar.cBox_tween
        menu.clear()
        wut().add_actionToCheckbox(menu, [cBox_animBar, cBox_tween, cBox_viewFBar])

        cBox_animBar.setChecked(True)
        cBox_viewFBar.setChecked(True)
        cBox_tween.setChecked(True)

        cBox_animBar.stateChanged.connect(lambda : self.hide_wid(wid_main, cBox_animBar, wid_main.wid_animBar))
        cBox_viewFBar.stateChanged.connect(lambda: self.hide_wid(wid_main, cBox_viewFBar, wid_main.wid_viewFit))
        cBox_tween.stateChanged.connect(lambda   : self.hide_wid(wid_main, cBox_tween, wid_main.wid_tween))

        cBox_animBar.setChecked(True)
        cBox_viewFBar.setChecked(True)
        cBox_tween.setChecked(False)

    def hide_wid(self, wid_main, checkbox, wid):
        state = wut().get_checkBoxState(checkbox)
        if state == 0:
            wid.setVisible(False)
            wid_main.resize_widget()
        elif state == 1:
            wid.setVisible(True)
            wid_main.resize_widget()


    def fill_menuChar(self, wid_main, menu):
        menu.clear()
        user       = gut().get_user()
        name_char  = ''
        list_chars = mut().get_listChars(var().get_name_animSet())

        if list_chars:
            name_char = var().get_charFromNS(list_chars[0])
            for i in range(len(list_chars)):
                menu.addAction(list_chars[i], lambda ival = i, ns=list_chars[i]: self.rename_btn(wid_main, ns))
            wid_main.actual_namespace = list_chars[0]
        else:
            asset = mut().get_asset_from_sn()
            if asset:
                name_char = ''
            # else:
            #     name_char = wid_main.wid_menuBar.btn_char.text()

        if user in var().name_wonderUsers():
            menu.addSeparator()
            menu.addAction('Load from...', lambda : self.open_allModelsDial(wid_main))

        self.rename_btn(wid_main, name_char)

    def open_allModelsDial(self, wid_main):
        dial = animUI_allModel_dialog(wid_main)
        res  = dial.exec_()
        if res == dial.Accepted:
            sel = dial.get_model()
            if sel:
                wid_main.wid_view.load_modelFromFile(sel)
            else:
                print 'nothing selected'
        dial.deleteLater()

    def rename_btn(self, wid_main, namespace):
        '''
        Changement de personnage
        -> Mets a jour btn_char, ainsi que les scenes de shapes
        :param wid_main:
        widget parent
        :param name_char:
        personnage defini
        :return:
        '''
        wid_main.actual_namespace = namespace
        name_char = var().get_charFromNS(namespace) # Le nom qui doit etre afficher dans le bouton
        # Si on est dans une scene de setup ou de ForAnim,  namespace = ''
        # On utilise alors le nom de la scene pour retrouver l'asset a afficher
        asset = ''
        if not name_char:
            asset = mut().get_asset_from_sn()
            if asset:
                name_char = asset

        btn_char   = wid_main.wid_menuBar.btn_char
        btnI_photo = wid_main.wid_photo.btnI_photo
        lbl_photo  = wid_main.wid_photo.lbl_photo
        if not btn_char.text() == name_char:
            btn_char.setText(name_char)
            print '#\n# Lock animUI on [', name_char, ']'
            # Change photo
            if not asset:
                asset = var().get_assetFromNS(btn_char.text(), namespace)

            path_icon = self.define_picture(mut().get_project(), asset)
            wut().set_pixmap(btnI_photo, path_icon)

            bCmds().check_charVisibility(wid_main.actual_namespace, lbl_photo)

            name_asset = name_char.split(':')[0]
            lbl_photo.setText(name_asset)

            wid_main.wid_view.change_asset()
            wid_main.wid_view.canvas0.set_asset(wid_main.actual_namespace)

    def define_picture(self, project, asset):
        pic_def = var().path_iconDefault() + '\\animUI_baseCharPic.png'
        pic_chr = var().path_iconAsset(project, asset)
        pic = ''
        if gut().check_fileExists(pic_chr):
            pic = pic_chr
        else:
            pic = pic_def
        print '#\n# Changing picture to : ', pic, '\n#'
        return pic

    def load_selected(self, wid_main):
        name_char   = mut().get_selectedAssetId()
        actual_char = wid_main.wid_menuBar.btn_char.text()
        if name_char and not name_char == actual_char:
            print 'Load ', name_char
            self.rename_btn(wid_main, name_char)