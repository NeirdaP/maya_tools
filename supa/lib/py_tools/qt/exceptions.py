class UserCancelledWarning(Warning):
    message = 'Cancelled by user.'

    def __init__(self, *args, **kwargs):
        super(UserCancelledWarning, self).__init__(self.message, *args, **kwargs)
