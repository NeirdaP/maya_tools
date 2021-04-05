import logging
from qtpy import QtGui


class Style(object):
    colors = {
        'dark grey': [30, 30, 30],
        'yellow': [255, 255, 10],
        'light yellow': [255, 255, 120],
        'green': [100, 255, 100],
        'blue': [50, 200, 255],
        'light blue': [90, 200, 200],
        'red': [255, 140, 90],
        'orange': [255, 100, 0],
    }
    align_types = {
        'left': 'AlignLeft',
        'center': 'AlignCenter',
        'right': 'AlignRight'
    }
    text_color = 'dark grey'        # default text color
    font = 'bold'                   # default font type

    @staticmethod
    def _init_logger(function_name):
        logger = logging.getLogger('{}.{}'.format(__name__, function_name))
        logger.setLevel(logging.INFO)
        return logger

    @staticmethod
    def get_color_name(color):
        if color not in Style.colors:
            raise NameError("color '{}' is not referenced yet.".format(color))
        corresponding_color = Style.colors.get(color, (0, 0, 0))
        q_color = QtGui.QColor(
            corresponding_color[0],
            corresponding_color[1],
            corresponding_color[2])
        color_name = q_color.name()

        return color_name

    @staticmethod
    def get_align_syntaxe(align_type):
        if align_type not in Style.align_types:
            raise NameError(
                "align_type '{}' is not referenced yet.".format(align_type))

    @staticmethod
    def get_color(color):
        logger = Style._init_logger('get_color')
        style_color = Style.colors.get(color)
        logger.debug("Getting color {}... : {}".format(color, style_color))
        return style_color

    @staticmethod
    def get_style(
            q_class='QWidget',
            bg_color=None,
            font=None,
            text_color=None,
            align=''):
        '''
        examples:
        QWidget {font: bold; color: dark grey; background_color: yellow}
        QLabel {qproperty-alignment: AlignRight; color: green}
        '''
        logger = Style._init_logger('get_style')
        logger.debug('get_style()...')
        logger.debug('q_class={}'.format(q_class))
        logger.debug('bg_color={}'.format(bg_color))
        logger.debug('font={}'.format(font))
        logger.debug('text_color={}'.format(text_color))
        logger.debug('align={}'.format(align))

        style_string = ''
        if font:
            if font == 'default':
                font = Style.font
            font_style = 'font: {};'.format(font)
            style_string += font_style

        if text_color:
            if text_color == 'default':
                text_color = Style.text_color
            text_color_style = 'color: {};'.format(
                Style.get_color_name(text_color))
            style_string += text_color_style

        if align:
            align_style = 'qproperty-alignment: {};'.format(
                Style.get_align_syntaxe(align))
            style_string += align_style

        if bg_color:
            bg_color_style = 'background-color: {};'.format(
                Style.get_color_name(bg_color))
            style_string += bg_color_style

        # Compute style string
        style = (
            '%s {%s}'
            % (q_class, style_string))

        logger.debug('Returning style: {}.'.format(style))
        return style

    @staticmethod
    def get_colored_style(
            q_class='QWidget',
            bg_color=None,
            font=None,
            text_color=None,
            align=''):

        colored_style = Style.get_style(
            q_class=q_class,
            bg_color=bg_color,
            font=font,
            text_color=Style.text_color,
            align=align
        )

        return colored_style
