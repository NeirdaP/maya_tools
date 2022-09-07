from qtpy import QtWidgets, QtCore

from ...animUI_command_lib.animUI_btnMayaCmds import animUI_btnMayaCmds as bmCmds
from ...animUI_command_lib.animUI_btnCmds     import animUI_btnCmds     as bCmds


import maya.cmds

print(("WARNING: OBSOLETE MODULE %r" % __file__))

# class animUI_MyControl(viewGUI.Control):
#     def on_mouse_press(self, event):
#         if event.modifiers() and event.button() == QtCore.Qt.LeftButton:
#             self.trigger()
#             return True
#         elif event.button() == QtCore.Qt.RightButton:
#             return True
#         else:
#             return super(animUI_MyControl, self).on_mouse_press(event)
#
#     def on_mouse_release(self, event):
#         '''
#         #Beware ! to have this call, you must have returned True in on_mouse_press() !!!
#         '''
#         if not event.modifiers() and event.button() == QtCore.Qt.RightButton and self.scene().get_allow_menu():
#             self.create_rightClick_menu()
#             return True
#         else:
#             return super(animUI_MyControl, self).on_mouse_release(event)
#
#     def is_right_click(self):
#         return QtWidgets.QApplication.mouseButtons() & QtCore.Qt.RightButton
#     def is_left_click(self):
#         return QtWidgets.QApplication.mouseButtons() & QtCore.Qt.LeftButton
#     def is_middle_click(self):
#         return QtWidgets.QApplication.mouseButtons() & QtCore.Qt.MiddleButton
#
#     def get_ns(self):
#         return ''
#
#     def trigger_from_group(self):
#         ns   = self.get_ns()
#         ctrl = ns + self._control_id
#         self.do_select(ctrl, 'toggle')
#
#     def trigger(self):
#         ns   = self.get_ns()
#         ctrl = ns + self._control_id
#
#         if self.scene().is_shift_down():
#             self.do_select(ctrl, 'toggle')
#         elif self.scene().is_ctrl_down():
#             self.do_select(ctrl, 'remove')
#         else:
#             self.do_select(ctrl, 'replace')
#
#     def do_select(self, ctrl, mode):
#         if maya.cmds.objExists(ctrl):
#             if   mode == 'toggle':
#                 maya.cmds.select(ctrl, tgl=True)
#                 print 'select toggle', ctrl
#             elif mode == 'remove':
#                 maya.cmds.select(ctrl, d=True)
#                 print 'select remove', ctrl
#             elif mode == 'replace':
#                 maya.cmds.select(ctrl, add=True)
#                 print 'select replace', ctrl
#         else:
#             maya.cmds.warning(ctrl, '  does not exist')
#
#     def create_rightClick_menu(self):
#         ctrl = self.get_ns() + self._control_id
#         attr = maya.cmds.listAttr(ctrl, k=True, u=True)
#
#         # Menu Selection
#         menu_sel = QtWidgets.QMenu('Selection')
#         menu_sel.addAction('REVERSE  selection', lambda : bmCmds().selection_mirrorReverse('reverse', name=self._control_id, ns=self.get_ns()))
#         menu_sel.addAction('MIRROR   selection', lambda : bmCmds().selection_mirrorReverse('mirror', name=self._control_id, ns=self.get_ns()))
#
#         # Menu Anim curves
#         menu_anim = QtWidgets.QMenu('Animation')
#         menu_anim.addAction('Set KeyFrame', lambda : bmCmds().key_anim('one', self.get_ns(), ctrl=self._control_id))
#
#         # Menu Switch Parent
#         menu_prnt = QtWidgets.QMenu('Parent Switch')
#         bmCmds().create_menuParentSwitch(menu_prnt, anim=ctrl, attr='parentSwitch')
#         # Menu
#         menu = QtWidgets.QMenu()
#         menu.addAction(self._control_id, lambda : maya.cmds.select(ctrl, r=True))
#         menu.addSeparator()
#         menu.addMenu(menu_sel)
#         menu.addSeparator()
#         menu.addMenu(menu_anim)
#         menu.addAction('Reset Attibutes  ', lambda : bCmds().reset_attributs())
#         menu.addSeparator()
#         if 'ik' in attr:
#             menu.addAction('Switch IK FK', lambda : bCmds().switch_IKFK())
#             menu.addSeparator()
#         if 'parentSwitch' in attr:
#             menu.addMenu(menu_prnt)
#             menu.addSeparator()
#
#         pos     = QtGui.QCursor.pos()
#         new_pos = QtCore.QPoint(pos.x() + 5, pos.y())
#         menu.exec_(new_pos)
#
#         menu_sel.deleteLater()
#         menu_anim.deleteLater()
#         menu.deleteLater()
#
# class animUI_MyControl_grp(viewGUI.Control):
#     def on_mouse_press(self, event):
#         '''
#         #Beware ! to have this call, you must have returned True in on_mouse_press() !!!
#         '''
#         if event.modifiers():
#             if event.modifiers() == QtCore.Qt.ShiftModifier:
#                 self.scene().trigger()
#                 self.trigger_all()
#                 self.set_highlight(False)
#                 return True
#         else:
#             return super(animUI_MyControl_grp, self).on_mouse_press(event)
#
#     def is_right_click(self):
#         return QtWidgets.QApplication.mouseButtons() & QtCore.Qt.RightButton
#     def is_left_click(self):
#         return QtWidgets.QApplication.mouseButtons() & QtCore.Qt.LeftButton
#     def is_midlle_click(self):
#         return QtWidgets.QApplication.mouseButtons() & QtCore.Qt.MidButton
#     def is_shift_down(self):
#         return QtWidgets.QApplication.keyboardModifiers() & QtCore.Qt.ShiftModifier
#     def is_ctrl_down(self):
#         return QtWidgets.QApplication.keyboardModifiers() & QtCore.Qt.ControlModifier
#
#     def trigger_all(self):
#         if self._child_controls:
#             self.trigger_as_group()
#             for child in self._child_controls:
#                 child.trigger_from_group()
#         else:
#             self.trigger()
#
#     def trigger_as_group(self):
#         if not self.is_shift_down():
#             maya.cmds.select(cl=True)
#
#     def trigger(self):
#         pass
#
# class animUI_MyControl_select(animUI_MyControl):
#     def get_ns(self):
#         return self.scene().get_asset()
#
# class animUI_MyControl_custom(animUI_MyControl):
#     def get_ns(self):
#         return ''
#
# class animUI_MyControl_command(viewGUI.Control):
#     def trigger(self):
#         print 'CONTROL ITEM', self._control_id, 'was triggered'
#
# class animUI_MyControl_AWShow(viewGUI.Control):
#     def trigger(self):
#         ns   = self.scene().get_asset()
#         ctrl = ns + self._control_id
#         state = maya.cmds.getAttr(ctrl + '.v')
#         val   = 1
#         if state:
#             val = 0
#         maya.cmds.setAttr(ctrl + '.v', val)
