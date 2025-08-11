from maya import cmds
from datetime import datetime as dt

from maya_tools.src.lib.py_tools.features.sanity_check import view
from maya_tools.src.lib.py_tools.features.sanity_check.checks import Check
from maya_tools.src.lib.py_tools.features.sanity_check.checks import (
    REGISTERED_CHECKS)
from smks_core.src.linguistics.naming_conventions.naming_convention import (
    NamingConvention)


class Controller(object):
    def __init__(self, *args, **kwargs):
        super(Controller, self).__init__(*args, **kwargs)
        self.view = None
        self.checks = []

    def get_time_str(self, now=dt.now(), precision=3):
        """
        :param now: the time that represents the present moment, default = dt.now()
        :type now: datetime
        :param precision: number of decimal places after the second, default = 3
        :type precision: int
        :return: time in this format : "JJ/MM/AAAA hh:mm:ss.ms"
        :rtype: str
        """
        temps = (str(now)).split()  # temps = ['AAAA-MM-JJ','hh:mm:ss.micro secondes']
        temps[1] = temps[1].split('.')  # temps = ['AAAA-MM-JJ',['hh:mm:ss','micro secondes']]
        temps = [temps[0],temps[1][0] + str(round(float("0." + temps[1][1]), precision))[1:]]  #temps = ['AAAA-MM-JJ','hh:mm:ss.ms']
        temps[0] = temps[0].split('-')  # temps = ['AAAA','MM','JJ'],['hh:mm:ss.ms']
        temps = ' ' + ' '.join(('/'.join((temps[0][2], temps[0][1], temps[0][0])), temps[1]))
        return temps

    @staticmethod
    def create_cubes():  # adapte a Maya
        for i in range(10):
            # bpy.ops.mesh.primitive_cube_add(size=2, enter_editmode=False,
            # align='WORLD', location=(i, i, i), scale=(1, 1, 1))
            cube = cmds.polyCube()[0]
            cmds.xform(cube, translation=(i, i, i), worldSpace=True)

    def open_color_window(self):
        window = view.ColorsWindow(self, parent=self.view)
        window.show()
        print("ColorsWindow open")

    @staticmethod
    def change_bg_color(r, g, b):
        cmds.displayRGBColor('background', r, g, b)

    @staticmethod
    def select_item(items, *args, **kwargs):
        print(('Selecting: {}'.format(items)))
        cmds.select(items, *args, **kwargs)

    def open_check_window(self, check):
        # open_check_window(check_name: str, list_checks: List[str])
        """Opens the check window by launching all the functions necessary for its proper functioning.
        Be careful, the "OK" button is used to keep the window open. Do not remove it if you do not have a
        solution to fulfill its function.

        :param check: [ParamDescription], defaults to [DefaultParamVal]
        :type check: Check
        """
        window = view.CheckDialog(self, check, parent=self.view)
        window.show()
        print(("CheckDialog open", self.get_time_str(precision=6)))

    @staticmethod
    def test_naming_conventions():
        from smks_core.src.maya.naming_conventions.constants import (
            DEFAULT_NAMING_CONVENTION)
        naming_convention: NamingConvention = DEFAULT_NAMING_CONVENTION
        my_name_list = cmds.ls(type='transform')
        exceptions = []
        for item in my_name_list:
            print(item)
            try:
                type_part = naming_convention.get_type_part(item)
            except Exception as e:
                exceptions.append(e)

        if exceptions:
            for exception in exceptions:
                print(exception)

    def add_registered_checks(self):
        """
        Store a new check instance in self_checks
        """
        print(('Adding {} registered checks...'.format(len(REGISTERED_CHECKS))))
        for check_class in REGISTERED_CHECKS:
            print(('\t- {}'.format(str(check_class))))
            # cast a new check instance
            check = check_class(self)
            self.checks.append(check)
            self.view.add_check_button(check)

    def show_view(self):
        self.view = view.View(self)
        self.add_registered_checks()
        self.view.show()
        return self.view
