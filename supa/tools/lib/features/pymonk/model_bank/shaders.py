from supa.tools.lib.py_tools.maya import display, shaders

COLOR_DICT = {
    'yellow': (1, 1, 0),
    'green': (0, 1, 0),
    'blue': (0, 0, 1),
    'red': (1, 0, 0),
}


def set_guide_display(items, color_name):
    shader_base_name = '_'.join([color_name, 'guide', 'lambert'])

    default_color = (1, 1, 0)
    color = COLOR_DICT.get(color_name, default_color)
    incandescence = [_ * 0.25 for _ in color]
    shader = shaders.assign_lambert(
        items, shader_base_name, use_existing=True)
    shaders.set_color(shader, color)
    shaders.set_incandescence(shader, incandescence)
    for item in items:
        display.set_color(item, color_name)
