'''
icon class
'''
import os
from PySide2.QtGui import QIcon

ICON_FOLDER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons')

class Icon(QIcon):
	"""docstring for Icon"""
	def __init__(self, icon_type='', *args, **kwargs):
		
		self.icon_path=''
		self._get_icon_path(icon_type)

		super(Icon, self).__init__(self.icon_path, *args, **kwargs)

	def _get_icon_path(self, icon_type):

		'''
		method to get icon path from icon keyword

		icon: str, icon name
		'''
		icon_path = None

		if icon_type == 'folder': self.icon_path = os.path.join(ICON_FOLDER_PATH, 'folder.png')
		elif icon_type == 'plus': self.icon_path = os.path.join(ICON_FOLDER_PATH, 'plus.png')
		elif icon_type == 'minus': self.icon_path = os.path.join(ICON_FOLDER_PATH, 'minus.png')
		elif icon_type == 'refresh': self.icon_path = os.path.join(ICON_FOLDER_PATH, 'refresh.png')
		elif icon_type == 'hand_holding_wrench': self.icon_path = os.path.join(ICON_FOLDER_PATH, 'hand_holding_wrench.png')
		elif icon_type == 'cartoon_cogwheel': self.icon_path = os.path.join(ICON_FOLDER_PATH, 'cartoon_cogwheel.png')
		
		