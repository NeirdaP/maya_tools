'''
classes to generate buttons from Qt
'''

from PySide2.QtWidgets import QPushButton
from . import icon

class Button(QPushButton):

    def __init__(
        self,
        text='',
        callback=None,
        tool_tip='',
        icon_type='',
        icon_path='',
        background_color_name='red',
        background_rgb=None,
        border_style='',
        border_width='',
        border_radius='5px',
        border_color_name='beige',
        border_rgb=None,
        *args,
        **kwargs
    ):

        super(Button, self).__init__(*args, **kwargs)

        if callback:
            self.clicked.connect(callback)

        self.setText(text)
        self._set_icon(icon_type, icon_path)
        self._set_style_sheet(
            background_color_name,
            background_rgb,
            border_style,
            border_width,
            border_radius,
            border_color_name,
            border_rgb)

        self.set_tool_tip(callback, tool_tip)

    def _set_icon(self, icon_type, icon_path):

        if icon_path:
            self.setIcon(icon.Icon(icon_path))
        elif icon:
            self.setIcon(icon.Icon(icon_type=icon_type))

    def set_tool_tip(self, callback, tool_tip):

        if not tool_tip:
            if callback:
                tool_tip = callback.__doc__
        if tool_tip:
            tool_tip = tool_tip.strip()

        print tool_tip
        self.setToolTip(tool_tip)

        return str(tool_tip)

    def _set_style_sheet(
        self, background_color_name, background_rgb,
        border_style, border_width, border_radius,
        border_color_name,
        border_rgb
    ):

        if border_radius and not border_style:
            border_style = 'outset'
        if border_radius and not border_width:
            border_width = '2px'

        if not background_rgb:
            background_rgb = (50, 50, 50)
        if not border_rgb:
            border_rgb = background_rgb

    '''
        self.released.connect(self._set_style_sheet_released)
        self.pressed.connect(self._set_style_sheet_pressed)

    def _set_style_sheet_released(
        self, background_rgb, border_style, border_width, border_radius,
        border_rgb
    ):

        self.setStyleSheet(
            'background-color: rgb{};'
            'border-style: {};'
            'border-width: {};'
            'border-radius: {};'
            'border-color: rgb{}'
            .format(
                background_rgb,
                border_style,
                border_width,
                border_radius,
                border_rgb))

    def _set_style_sheet_pressed(self):

        self.setStyleSheet('border-style: inset')
    '''