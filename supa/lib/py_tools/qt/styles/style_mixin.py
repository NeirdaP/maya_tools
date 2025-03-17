from typing import Tuple

from smks_core.src.logging import LOGGER
from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.qt.styles.enums import (CssColor, CssWidth, CssCorner,
                                               CssLabel)


class StyleMixin:
    _widget_type = ''

    _background_color = None
    _text_color = CssColor.TEXT
    _outline_width = CssWidth.OUTLINE
    _outline_style = 'solid'
    _outline_color = CssColor.OUTLINE
    _radius: int = CssCorner.RADIUS
    _padding: int = None

    _hover_background_color = CssColor.BACKGROUND_HOVERED

    _checked_background_color = CssColor.BACKGROUND_CHECKED
    _checked_outline_width = CssWidth.OUTLINE_CHECKED
    _checked_outline_style = 'solid'
    _checked_outline_color = CssColor.OUTLINE_CHECKED

    _marked_background_color = CssColor.BACKGROUND_MARKED
    _marked_outline_width: int = CssWidth.OUTLINE_MARKED
    _marked_outline_style: str = 'solid'
    _marked_outline_color = CssColor.OUTLINE_MARKED
    _marked_text_color = CssColor.TEXT_MARKED

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._original_style_sheet = self.styleSheet()  # store original sheet
        self._clickable = False  # Custom flag to track clickability
        self._marked = False
        self.update_style()

    @property
    def padding_option(self):
        return self._get_option(CssLabel.PADDING, values=(self._padding,))

    @property
    def background_color_option(self):
        return self._get_option(CssLabel.BACKGROUND_COLOR,
                                values=(self._background_color,))

    @property
    def text_color_option(self):
        return self._get_option(CssLabel.COLOR, values=(self._text_color,))

    @property
    def outline_option(self):
        return self._get_option(CssLabel.BORDER,
                                values=(self._outline_width,
                                        self._outline_style,
                                        self._outline_color))

    @property
    def outline_radius_option(self):
        return self._get_option(CssLabel.BORDER_RADIUS, values=(self._radius,))

    @property
    def marked_text_color_option(self):
        return self._get_option(CssLabel.COLOR,
                                values=(self._marked_text_color,))

    @property
    def marked_outline_option(self):
        return self._get_option(CssLabel.BORDER,
                                values=(self._marked_outline_width,
                                        self._marked_outline_style,
                                        self._marked_outline_color))

    @property
    def marked_outline_radius_option(self):
        return self._get_option(CssLabel.BORDER_RADIUS, values=(self._radius,))

    @property
    def hover_background_color_option(self):
        return self._get_option(CssLabel.BACKGROUND_COLOR,
                                values=(self._hover_background_color,))

    @property
    def checked_background_color_option(self):
        return self._get_option(CssLabel.BACKGROUND_COLOR,
                                values=(self._checked_background_color,))

    @property
    def checked_outline_option(self):
        return self._get_option(CssLabel.BORDER,
                                values=(self._checked_outline_width,
                                        self._checked_outline_style,
                                        self._checked_outline_color))

    @property
    def marked_background_color_option(self):
        return self._get_option(CssLabel.BACKGROUND_COLOR,
                                values=(self._marked_background_color,))

    @property
    def default_option(self):
        return f"""{self._widget_type} {{
                    {self.background_color_option}
                    {self.outline_option}
                    {self.text_color_option}
                    {self.outline_radius_option}
                    {self.padding_option}
                }}"""

    @property
    def marked_default_option(self):
        return f"""{self._widget_type} {{
                    {self.background_color_option}
                    {self.marked_outline_option}
                    {self.marked_outline_radius_option}
                    {self.marked_text_color_option}
                    {self.padding_option}
                }}"""

    @property
    def hover_option(self):
        return f"""{self._widget_type}:hover {{
                    {self.hover_background_color_option}
                }}"""

    @property
    def checked_option(self):
        return f"""{self._widget_type}:checked {{
                        {self.checked_background_color_option}
                        {self.checked_outline_option}
                        {self.outline_radius_option}
                        {self.text_color_option}
                    }}"""

    @property
    def marked_checked_option(self):
        return f"""{self._widget_type}:checked {{
                        {self.marked_background_color_option}
                        {self.marked_outline_option}
                        {self.marked_outline_radius_option}
                        {self.text_color_option}
                    }}"""

    @property
    def default_style(self):
        return f"""
                {self._widget_type} {{
                    {self.background_color_option}
                    border: none;
                    color: grey;
                }}
                {self._widget_type}:hover {{
                    {self.hover_background_color_option};
                }}
                """

    @property
    def marked_style(self):
        return f"""
                {self.marked_default_option}
                {self.hover_option}
                {self.marked_checked_option}
                """

    @property
    def clickable_style(self):
        return f"""
                {self.default_option}
                {self.hover_option} 
                {self.checked_option}
                """

    @property
    def style_sheet(self):
        if self._marked:
            LOGGER.info('self.marked_style:')
            LOGGER.info(f'{self.marked_style}')
            return self.marked_style
        elif self._clickable:
            return self.clickable_style
        else:
            return self.default_style

    @staticmethod
    def _get_css_value(value) -> str:
        if value is None:
            return ''
        if isinstance(value, int):
            value = f'{value}px'
        return value

    @classmethod
    def _get_option(cls, css_label: CssLabel, values: Tuple):
        check_type(values, tuple, 'values')
        valid_values = [cls._get_css_value(_) for _ in values if _]
        if valid_values:
            values_str = ' '.join(valid_values)
            return f'{css_label.value}: {values_str};'
        return ''

    def set_clickable(self, clickable: bool):
        """Enable or disable the button without changing its appearance."""
        self._clickable = clickable
        self.update_style()

    def set_marked(self, marked: bool):
        self._marked = marked
        self.update_style()

    def update_style(self):
        """Update the stylesheet based on clickability and checked state."""
        # LOGGER.info(f'style_sheet: {self.style_sheet}')
        self.setStyleSheet(self.style_sheet)
