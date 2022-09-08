import pymel.core as pm


class Check(object):
    def __init__(self, controller, *args, **kwargs):
        super(Check, self).__init__(*args, **kwargs)
        self.controller = controller
        self.items = []
        self.items = self.all_items
        self.warnings = {}
        self.errors = {}
        self.column_labels = ["Name", "State", "Message"]
        self.column_widths = [-1, ] * len(self.column_labels)
        # self.update_width_dict()
        self.width = 0

    def get_column_labels(self):
        return self.column_labels

    def get_item_report(self, item):
        print(('Getting item report from: {}'.format(item)))
        item_report = []

        for column_label in self.get_column_labels():
            if column_label == 'Name':
                print(('item.name(): {}'.format(item.name())))
                item_report.append(item.name())
            elif column_label == 'State':
                if item in list(self.warnings.keys()):
                    item_report.append('Warning')
                elif item in list(self.errors.keys()):
                    item_report.append('Error')
                else:
                    item_report.append('')
            elif column_label == 'Message':
                if item in list(self.warnings.keys()):
                    item_report.append(self.warnings.get(item))
                elif item in list(self.errors.keys()):
                    item_report.append(self.errors.get(item))
                else:
                    item_report.append('')
            else:
                raise TypeError('Unexpected report data {}'.format(
                    column_label))

        return item_report

    # def update_width_dict(self):
    #     for column_label in self.column_labels:
    #         if column_label in ('Name', 'State'):
    #             self.width_dict[column_label] = -1
    #         else:
    #             self.width_dict[column_label] = 5 * 7.2

    def get_phrase(self):
        return 'Got {} warning{} and {} error{} from {} tested items.'.format(
            len(self.warnings), 's' * (len(self.warnings) > 1),
            len(self.errors), 's' * (len(self.errors) > 1),
            len(self.items))

    def get_report(self):
        report_list =[]
        if len(self.warnings) >= 1:
            report_list.append("Warning{}".format('s' * (len(self.warnings) > 1)))
            report_list.extend([
                    '\t- {}: {}'.format(key, value)
                    for key, value in self.warnings.items()
                ])
        if len(self.errors) >= 1:
            report_list.append("Error{}".format('s' * (len(self.errors) > 1)))
            report_list.extend([
                '\t- {}: {}'.format(key, value)
                for key, value in self.errors.items()
            ])
        return '\n'.join(report_list) + '\n'

    @property
    def name(self):
        return self.__class__.__name__

    @property
    def label(self):
        return 'Check items {}s'.format(self.name)

    @property
    def all_items(self):
        return pm.ls(sl=False, type="transform")

    @property
    def selected_items(self):
        return pm.ls(sl=True, type='transform')

    def get_column_width_type(self, column_index):
        return self.column_widths[column_index]

    def run(self):
        """Run abstract test"""
        print((self.get_phrase()))
        print((self.get_report()))
        self.controller.open_check_window(self)


class Name(Check):
    def __init__(self, *args, **kwargs):
        super(Name, self).__init__(*args, **kwargs)

    def run(self):
        """Run Name test"""
        self.items = self.all_items
        # print(self.items)
        for item in self.items:
            if '|' in item.name():
                self.errors[item] = 'Has the same name as another asset !'
        super(Name, self).run()


class Position(Check):
    def __init__(self, *args, **kwargs):
        super(Position, self).__init__(*args, **kwargs)

    def run(self):
        """Run Position test"""
        # print(self.items)
        self.items = self.all_items
        translates = [".tx", ".ty", ".tz"]
        for item in self.items:
            for t in translates:
                if pm.getAttr(item.name() + t) != 0:
                    self.warnings[item] = "The position is different from 0 0 0."
                    break
        super(Position, self).run()


class Rotation(Check):
    def __init__(self, *args, **kwargs):
        super(Rotation, self).__init__(*args, **kwargs)

    def run(self):
        """Run Rotation test"""
        # print(self.items)
        self.items = self.all_items
        rotations = [".rx", ".ry", ".rz"]
        for item in self.items:
            for r in rotations:
                if pm.getAttr(item.name() + r) != 0:
                    self.warnings[item] = "The rotation is different from 0 0 0."
                    break
        super(Rotation, self).run()


class Bksn(Check):
    def __init__(self, *args, **kwargs):
        super(Bksn, self).__init__(*args, **kwargs)
        self.items = self.all_bksns

    @property
    def all_bksns(self):
        return pm.ls('*_BKSN', r=True)

    def get_report(self):
        report_dict = dict()
        report_dict.update(self.warnings)
        report_dict.update(self.errors)
        report_list = ['\t{}'.format(value) for value in list(report_dict.values())]
        return '\n'.join(report_list)

    def run(self):
        """Run BKSN test"""
        if not self.items:
            self.warnings[0] = 'No BKSN could be found in the scene.'
        elif len(self.items) > 1:
            self.warnings[len(self.items)] = 'More than one BKSN were found ' \
                                             'in the scene.'
        super(Bksn, self).run()


REGISTERED_CHECKS = [
    Name,
    Position,
    Rotation,
    Bksn,
]


