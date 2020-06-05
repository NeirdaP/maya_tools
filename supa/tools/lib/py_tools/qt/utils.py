def get_nice_name(callback):
    return ' '.join([n.capitalize() for n in callback.__name__.split('_')])


def get_tool_tip(callback):
    tool_tip = callback.__doc__
    if tool_tip:
        tool_tip = tool_tip.strip()
    return str(tool_tip)
