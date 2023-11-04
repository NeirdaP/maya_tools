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


def progress_step(message):
    def _progress_step(func):
        def wrapper(self, *args, **kwargs):
            self.progress_manager.start_progress(asset, depth)
            result = func(self, *args, **kwargs)
            self.progress_manager.end_progress(message)
            return result
        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        return wrapper
    progress_step.__name__ = _progress_step.__name__
    progress_step.__doc__ = _progress_step.__doc__
    return _progress_step