from smks_core.src.logging import LOGGER
from supa.lib.py_tools.qt.styles.enums import CssColor, CssWidth, CssCorner


class StyleMixin:
    _widget_type = ''
    _background_color = CssColor.BACKGROUND
    _outline_width = CssWidth.OUTLINE
    _outline_color = CssColor.OUTLINE
    _hovered_background_color = CssColor.BACKGROUND_HOVERED
    _checked_background_color = CssColor.BACKGROUND_CHECKED
    _checked_outline_width = CssWidth.OUTLINE_CHECKED
    _checked_outline_color = CssColor.OUTLINE_CHECKED
    _radius = CssCorner.RADIUS
    _text_color = CssColor.TEXT

    _marked_background_color = CssColor.BACKGROUND_MARKED
    _marked_outline_width = CssWidth.OUTLINE_MARKED
    _marked_outline_color = CssColor.OUTLINE_MARKED

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._clickable = False  # Custom flag to track clickability
        self._marked = False
        self.update_style()

    @property
    def default_style(self):
        return f"""
                {self._widget_type} {{
                    background-color: {self._background_color};
                    border: none;
                    color: grey;
                }}
                {self._widget_type}:hover {{
                    background-color: {self._background_color};
                }}
                """

    @property
    def marked_style(self):
        return f"""
                {self._widget_type} {{
                    background-color: {self._marked_background_color};
                    border: {self._marked_outline_width}px 
                     solid {self._marked_outline_color};
                    color: {self._text_color};
                    border-radius: {self._radius}px;
                    padding: 5px;
                }}
                {self._widget_type}:hover {{
                    background-color: {self._hovered_background_color};
                }}
                {self._widget_type}:checked {{
                    background-color: {self._marked_background_color};
                    border: {self._marked_outline_width}px
                     solid {self._marked_outline_color};
                    color: {self._text_color};
                    border-radius: {self._radius}px;
                }}
                """

    @property
    def clickable_style(self):
        return f"""
                {self._widget_type} {{
                    background-color: {self._background_color};
                    border: {self._outline_width}px 
                     solid {self._outline_color};
                    color: {self._text_color};
                    border-radius: {self._radius}px;
                    padding: 5px;
                }}
                {self._widget_type}:hover {{
                    background-color: {self._hovered_background_color};
                }}
                {self._widget_type}:checked {{
                    background-color: {self._checked_background_color};
                    border: {self._checked_outline_width}px
                     solid {self._checked_outline_color};
                    color: {self._text_color};
                    border-radius: {self._radius}px;
                }}
                """

    @property
    def style_sheet(self):
        if self._marked:
            LOGGER.info('Returning marked_style')
            LOGGER.info(self.marked_style)
            return self.marked_style
        elif self._clickable:
            LOGGER.info('Returning clickable_style')
            LOGGER.info(self.clickable_style)
            return self.clickable_style
        else:
            LOGGER.info('Returning default_style')
            LOGGER.info(self.default_style)
            return self.default_style

    def set_clickable(self, clickable: bool):
        """Enable or disable the button without changing its appearance."""
        self._clickable = clickable
        self.update_style()

    def set_marked(self, marked: bool):
        self._marked = marked
        self.update_style()

    def update_style(self):
        """Update the stylesheet based on clickability and checked state."""
        self.setStyleSheet(self.style_sheet)
