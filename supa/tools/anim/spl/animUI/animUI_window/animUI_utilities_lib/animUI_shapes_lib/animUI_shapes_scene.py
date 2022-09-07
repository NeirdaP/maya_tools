from qtpy import QtWidgets, QtGui, QtCore

from ...animUI_command_lib.animUI_btnMayaCmds import animUI_btnMayaCmds as bmCmds
from ...animUI_command_lib.animUI_btnCmds     import animUI_btnCmds     as bCmds


import maya.cmds

print(("WARNING: OBSOLETE MODULE %r" % __file__))

#
# class animUI_MyScene(viewGUI.EditableGUIScene):
#     def mousePressEvent(self, event):
#         if not self.is_editing() and event.button() == QtCore.Qt.RightButton and not self.itemAt(event.scenePos()):
#             if not event.modifiers() == QtCore.Qt.AltModifier: # Autorise le dezoom avec alt clic droit
#                 self.trigger()
#                 return False
#         else:
#             return super(animUI_MyScene,self).mousePressEvent(event)
#
#     def set_my_bg_light_color(self, color):
#         self._config['bg.light.color'] = color
#         self._apply_config()
#
#     def is_right_click(self):
#         return QtWidgets.QApplication.mouseButtons() & QtCore.Qt.RightButton
#     def is_left_click(self):
#         return QtWidgets.QApplication.mouseButtons() & QtCore.Qt.LeftButton
#
#     def set_shift(self, val):
#         self.is_shift_keyboard = val
#     def set_ctrl(self, val):
#         self.is_ctrl_keyboard = val
#     def get_shift(self):
#         return self.is_shift_keyboard
#     def get_ctrl(self):
#         return self.is_ctrl_keyboard
#
#     def trigger(self):
#         # Clear la selection quelque soit le clic mais ne print que quand c'est le clic gauche
#         if not self.is_shift_down():
#             sel = maya.cmds.ls(sl=True)
#             maya.cmds.select(cl=True)
#
#             if self.is_left_click() and sel:
#                 print 'Select clear'
#             elif self.is_right_click():
#                 maya.cmds.select(sel, r=True)
#                 if self.get_allow_menu():
#                     self.create_rightClick_menu()
#                     pass
#
#     def create_rightClick_menu(self):
#         ns   = self.get_asset() + ':'
#         pos  = QtGui.QCursor.pos()
#
#         # Menu Selection
#         menu_sel = QtWidgets.QMenu('Selection')
#         menu_sel.addAction('REVERSE  selection', lambda: bmCmds().selection_mirrorReverse('reverse'))
#         menu_sel.addAction('MIRROR   selection', lambda: bmCmds().selection_mirrorReverse('mirror'))
#         menu_sel.addAction('Select ALL', lambda: bmCmds().select_allCharControls(ns=ns))
#
#         # Menu Anim curves
#         menu_anim = QtWidgets.QMenu('Animation')
#         menu_anim.addAction('Select ALL anim curves', lambda: bmCmds().select_allAnimCurves())
#         menu_anim.addAction('Select Character anim curves', lambda: bmCmds().select_charAnimCurves(char_ns=ns))
#         menu_anim.addAction('Key ALL', lambda: bmCmds().key_anim('all', ns))
#
#         # Menu
#         menu = QtWidgets.QMenu()
#         menu.addMenu(menu_sel)
#         menu.addSeparator()
#         menu.addMenu(menu_anim)
#         menu.addAction('Reset Attibutes  ', lambda: bCmds().reset_attributs())
#
#         new_pos = QtCore.QPoint(pos.x() + 5, pos.y())
#         menu.exec_(new_pos)
#
#         menu_sel.deleteLater()
#         menu_anim.deleteLater()
#         menu.deleteLater()
#
#     def set_asset(self, name):
#         self.asset = name
#
#     def get_asset(self):
#         return self.asset
#
#     def set_allow_menu(self, val):
#         self.allow_menu = val
#
#     def get_allow_menu(self):
#         return self.allow_menu
#
#     ### SHAPES ###
#     # ----- CROSS
#     @classmethod
#     def _get_cross_points(cls):
#         return [[0.248, 1.992], [-0.248, 1.992], [-0.248, 1.248], [-0.992, 1.248], [-0.992, 0.752], [-0.248, 0.752],
#                 [-0.248, 0.008], [0.248, 0.008], [0.248, 0.752], [0.992, 0.752], [0.992, 1.248], [0.248, 1.248],
#                 [0.248, 1.992]]
#     @classmethod
#     def _create_cross_shape_from_points(cls, parent, points):
#         return cls._create_path_shape(parent, points, factor=50, offset_x=50, offset_y=5)
#     @classmethod
#     def _create_cross_shape(cls, parent):
#         points = cls._get_cross_points()
#         return cls._create_cross_shape_from_points(parent, points)
#     # ----- ETOILE
#     @classmethod
#     def _get_etoile_points(cls):
#         return [[0.0, 0.0854], [0.2262, 0.3734], [0.5339, 0.3038], [0.525, 0.6022], [0.872, 0.7161], [0.6489, 0.9943],
#                 [0.8724, 1.2809], [0.5259, 1.3783], [0.5392, 1.7395], [0.201, 1.6153], [0.0, 1.9146], [-0.201, 1.6153],
#                 [-0.5392, 1.7395], [-0.5259, 1.3783], [-0.8724, 1.2809], [-0.6489, 0.9943], [-0.872, 0.7161],
#                 [-0.525, 0.6022], [-0.5339, 0.3038], [-0.2262, 0.3734], [0.0, 0.0854]]
#     @classmethod
#     def _create_etoile_shape(cls, parent):
#         points = cls._get_etoile_points()
#         return cls._create_arrow_shape_from_cross_points(parent, points)
#     # ----- IK
#     @classmethod
#     def _get_ik_points(cls):
#         return [[-0.3205, 1.9999], [-0.9871, 1.9999], [-0.9871, 0.0005], [-0.3205, 0.0005], [-0.3205, 1.9999], [0.0122, 1.9999], [0.0122, 0.0005], [0.6783, 0.0005], [0.6783, 0.6638], [1.3454, 0.0005], [2.01, 0.0005], [1.3444, 0.997], [2.0097, 1.9999], [1.3447, 1.9999], [0.6783, 1.3302], [0.6783, 1.9999], [0.0122, 1.9999]]
#     @classmethod
#     def _create_ik_shape(cls, parent):
#         points = cls._get_ik_points()
#         return cls._create_arrow_shape_from_cross_points(parent, points)
#     # ----- FK
#     @classmethod
#     def _get_fk_points(cls):
#         return [[0.0129, 1.9994], [-0.987, 1.9994], [-0.987, 1.3362], [-0.6584, 1.3362], [-0.6584, 1.003],
#                 [-0.987, 1.003], [-0.987, 0.6698], [-0.3208, 0.6698], [-0.3208, 0.0003], [-1.658, 0.0003],
#                 [-1.658, 1.9994], [-0.987, 1.9994], [0.0129, 1.9994], [0.0129, 0.0003], [0.6797, 0.0003],
#                 [0.6797, 0.6698], [1.3454, 0.0003], [2.0136, 0.0003], [1.3464, 1.003], [2.014, 1.9994],
#                 [1.3461, 1.9994], [0.6797, 1.3362], [0.6797, 1.9994], [0.0129, 1.9994]]
#     @classmethod
#     def _create_fk_shape(cls, parent):
#         points = cls._get_fk_points()
#         return cls._create_arrow_shape_from_cross_points(parent, points)
#     # ----- FINGERS
#     @classmethod
#     def _get_fingers_points(cls):
#         return [[-0.0002, 0.9742], [0.1044, 0.9602], [0.1551, 0.9491], [0.2042, 0.929], [0.2501, 0.9034],
#                 [0.2905, 0.8693], [0.3204, 0.8258], [0.3384, 0.7763], [0.3519, 0.7253], [0.3686, 0.6754],
#                 [0.3955, 0.6298], [0.4313, 0.5911], [0.453, 0.5414], [0.4151, 0.5028], [0.3634, 0.4874],
#                 [0.3131, 0.5039], [0.2772, 0.5428], [0.2542, 0.5921], [0.2303, 0.6335], [0.2299, 0.5728],
#                 [0.2329, 0.5231], [0.2345, 0.4697], [0.2354, 0.4173], [0.2348, 0.3646], [0.2328, 0.3119],
#                 [0.2283, 0.2595], [0.2213, 0.2072], [0.2083, 0.1563], [0.1852, 0.1081], [0.1613, 0.0889],
#                 [0.1262, 0.0891], [0.1031, 0.1077], [0.089, 0.1411], [0.0855, 0.1762], [0.0896, 0.5085],
#                 [0.0839, 0.1764], [0.0803, 0.1238], [0.0675, 0.0727], [0.033, 0.0368], [-0.0002, 0.0316],
#                 [-0.0285, 0.0479], [-0.0469, 0.0921], [-0.0528, 0.1442], [-0.0467, 0.5045], [-0.053, 0.176],
#                 [-0.0629, 0.1366], [-0.0899, 0.1156], [-0.1233, 0.1197], [-0.1513, 0.1564], [-0.1643, 0.2068],
#                 [-0.17, 0.2594], [-0.1654, 0.537], [-0.171, 0.2918], [-0.1842, 0.2567], [-0.2076, 0.2392],
#                 [-0.2409, 0.2494], [-0.2629, 0.2869], [-0.273, 0.3528], [-0.2786, 0.4055], [-0.2828, 0.4579],
#                 [-0.2855, 0.5105], [-0.2871, 0.5631], [-0.2858, 0.6158], [-0.282, 0.6683], [-0.2752, 0.7205],
#                 [-0.2644, 0.7721], [-0.2474, 0.822], [-0.2225, 0.8685], [-0.1893, 0.9096], [-0.1466, 0.9407],
#                 [-0.0974, 0.9595], [-0.0002, 0.9745], [-0.0002, 0.9742]]
#     @classmethod
#     def _create_fingers_shape(cls, parent):
#         points = cls._get_fingers_points()
#         return cls._create_arrow_shape_from_cross_points(parent, points)
#     # ----- FLY
#     @classmethod
#     def _get_fly_points(cls):
#         return [[1.0052, 0.701], [1.0052, 0.701], [1.0052, 0.701], [1.0177, 0.4687], [1.1613, 0.1432], [1.8089, 0.0246], [2.0639, 0.2791], [1.6253, 0.3661], [1.2907, 0.5725], [1.7008, 0.3494], [1.8666, 0.567], [1.5177, 0.6336], [1.2703, 0.7909], [1.5736, 0.6263], [1.6871, 0.7811], [1.4726, 0.855], [1.2538, 0.9021], [1.1181, 1.2275], [0.9979, 1.3623], [1.0052, 0.701], [1.0052, 0.701], [1.0052, 0.701], [0.9948, 0.701], [0.9948, 0.701], [0.9948, 0.701], [0.9823, 0.4687], [0.8387, 0.1432], [0.1911, 0.0246], [-0.0639, 0.2791], [0.3747, 0.3661], [0.7093, 0.5725], [0.2992, 0.3494], [0.1334, 0.567], [0.4823, 0.6336], [0.7297, 0.7909], [0.4264, 0.6263], [0.3129, 0.7811], [0.5274, 0.855], [0.7462, 0.9021], [0.8819, 1.2275], [1.0021, 1.3623], [0.9948, 0.701]]
#     @classmethod
#     def _create_fly_shape(cls, parent):
#         points = cls._get_fly_points()
#         return cls._create_arrow_shape_from_cross_points(parent, points)
