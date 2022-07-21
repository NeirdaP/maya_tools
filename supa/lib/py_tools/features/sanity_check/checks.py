from maya import cmds


class Check(object):
    def __init__(self, *args, **kwargs):
        super(Check, self).__init__(*args, **kwargs)
        self.items = []
        self.items = self.all_items
        self.warnings = {}
        self.errors = {}
        self.column_labels = ["Name", "X", "Y", "Z", "Warning"]
        self.width_dict = {}
        self.update_width_dict()
        self.width = 0

    def get_column_labels(self):
        return self.column_labels

    def update_width_dict(self):
        for column_label in self.column_labels:
            if column_label in ('Name', 'Warning'):
                self.width_dict[column_label] = -1
            else:
                self.width_dict[column_label] = 5 * 7.2

    def get_phrase(self):
        return 'Got {} warning{} from {} tested items:'.format(
            len(self.warnings), 's' * (len(self.warnings) > 1), len(self.items))

    def get_report(self):
        report_list = [
                '- {}: {}'.format(key, value)
                for key, value in self.warnings.iteritems()
            ]
        return '\n'.join(report_list)

    @property
    def name(self):
        return self.__class__.__name__

    @property
    def label(self):
        return 'Check items {}s'.format(self.name)

    @property
    def all_items(self):
        return cmds.ls(sl=False, type="transform")

    @property
    def selected_items(self):
        return cmds.ls(sl=True, type='transform')

    def get_column_type(self):
        return -1 if self.width == 0 else self.width

    def run(self):
        """Run abstract test"""
        print(self.get_phrase())
        print(self.get_report())


class Name(Check):
    def __init__(self, *args, **kwargs):
        super(Name, self).__init__(*args, **kwargs)

    def run(self):
        """Run Name test"""
        print(self.items)
        valid_names = ['top', 'persp']
        for item in self.items:
            if item not in valid_names:
                self.warnings[item] = 'Has no valid name.'
        super(Name, self).run()


class Position(Check):
    def __init__(self, *args, **kwargs):
        super(Position, self).__init__(*args, **kwargs)

    def run(self):
        """Run Position test"""
        super(Position, self).run()


class Rotation(Check):
    def __init__(self, *args, **kwargs):
        super(Rotation, self).__init__(*args, **kwargs)

    def run(self):
        """Run Rotation test"""
        super(Rotation, self).run()


class Bksn(Check):
    def __init__(self, *args, **kwargs):
        super(Bksn, self).__init__(*args, **kwargs)
        self.items = self.all_bksns

    @property
    def all_bksns(self):
        return cmds.ls('*_BKSN', r=True)

    def run(self):
        """Run BKSN test"""
        if not self.items:
            self.warnings[0] = 'No BKSN could be found in the scene.'
        elif len(self.items) > 1:
            self.warnings[len(self.items)] = 'More than one BKSN were found ' \
                                             'in the scene.'
        super(Bksn, self).run()


REGISTERED_CHECKS = [
    Name(),
    Position(),
    Rotation(),
    Bksn()
]
