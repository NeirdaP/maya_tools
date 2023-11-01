def update_asset_display(func):
    """Decorator that allows user notification for any raise exception.
    :rtype: object
    """
    def inner(self, *args, **kwargs):
        result = func(self, *args, **kwargs)
        self.update_current_asset_display()
        return result
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
