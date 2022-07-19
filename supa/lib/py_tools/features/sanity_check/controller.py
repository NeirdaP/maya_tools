from maya import cmds
from datetime import datetime as dt
from supa.lib.py_tools.features.sanity_check import view
from supa.lib.py_tools.features.sanity_check import Check


class Controller(object):
    def __init__(self, *args, **kwargs):
        super(Controller, self).__init__(*args, **kwargs)
        self.view = None

    def check_all_objects(
            self, check_type=Check.name, text="", selected=False,
            only_warnings=False):
        """According to the check_type parameter, launches the associated check,
        adds all the checks in the list_checks list, sets the warnings at the
        same time, then calls open_check_window.

        :param check_type: The type of check to be performed, defaults to Check.name
        :type check_type: Check
        :param text: No longer used for the moment but kept to maintain
        compatibility with the other codes, defaults to ""
        :type text: str
        :param selected: True to process only selected objects in the scene in
        Maya, False otherwise, defaults to False
        :type selected: bool
        :param only_warnings: True to only process objects with a warning,
        False otherwise, defaults to False
        :type only_warnings: bool
        """

        print(
            "\nappel check_all_objects(", check_type, ",", text, ",", selected,
            ",", only_warnings, ")")

        # test_naming_conventions()

        list_checks = []

        arrondi = 4
        decal = 6 + arrondi
        warnings = 0
        cases = 0
        warning_bool = None

        max_len_name = 0
        for asset in cmds.ls(selection=selected, type="transform"):
            max_len_name = max(max_len_name, len(asset))

        for asset in cmds.ls(selection=selected, type="transform"):
            cases += 1
            if check_type is Check.name:
                warning_bool = '|' in asset
                print(asset)
                list_checks.append([asset, "", "", ""])
            if check_type is Check.position:
                locaX = str(round(cmds.getAttr(asset + ".tx"), arrondi))
                locaY = str(round(cmds.getAttr(asset + ".ty"), arrondi))
                locaZ = str(round(cmds.getAttr(asset + ".tz"), arrondi))
                loca = " X = " + locaX + " " * (decal - len(locaX)) + " Y = " + locaY + " " * (
                        decal - len(locaY)) + " Z = " + locaZ + " " * (decal - len(locaZ))
                warning_bool = abs(cmds.getAttr(asset + ".tx")) + abs(cmds.getAttr(asset + ".ty")) + abs(
                    cmds.getAttr(asset + ".tz")) != 0.
                print(asset, ":", " " * (max_len_name - len(asset)), loca, "\t<-- warning"*warning_bool)
                list_checks.append([asset, locaX, locaY, locaZ])
            if check_type is Check.rotation:
                rotaX = str(round(cmds.getAttr(asset + ".rx"), arrondi))
                rotaY = str(round(cmds.getAttr(asset + ".ry"), arrondi))
                rotaZ = str(round(cmds.getAttr(asset + ".rz"), arrondi))
                rota = " X = " + rotaX + " " * (decal - len(rotaX)) + " Y = " + rotaY + " " * (
                        decal - len(rotaY)) + " Z = " + rotaZ + " " * (decal - len(rotaZ))
                warning_bool = abs(cmds.getAttr(asset + ".rx")) + abs(cmds.getAttr(asset + ".ry")) + abs(
                    cmds.getAttr(asset + ".rz")) != 0.
                print(asset, ":", " " * (max_len_name - len(asset)), rota, "\t<-- warning"*warning_bool)
                list_checks.append([asset, rotaX, rotaY, rotaZ])

            if warning_bool:
                list_checks[-1].append("<-- warning")
                warnings += 1
                warning_bool = False  # reinitialisation
            else:
                if only_warnings:
                    print(list_checks.pop(), "pop")
                    cases -= 1

        if check_type is Check.name:
            print(str(len(list_checks)) + " objects checked")
            list_checks.append([str(len(list_checks)) + " objects checked"])
        else:
            # print(str(warnings) + " warnings out of " + str(cases) + " cases tested in " + check_type)
            list_checks.append([str(warnings) + " warnings out of " + str(cases) + " cases tested in " + str(check_type)])

        self.open_check_window(str(check_type), list_checks)

    def get_time_str(self, now=dt.now(), precision=3):  #
        """
        def self.controller.get_time_str(now: dt = dt.now(), precision: int = 3)

        :param now:
        :type now:
        :param precision:
        :type precision:
        :return:
        :rtype:
        """
        temps = (str(now)).split()  # temps = ['AAAA-MM-JJ','hh:mm:ss.micro secondes']
        temps[1] = temps[1].split('.')  # temps = ['AAAA-MM-JJ',['hh:mm:ss','micro secondes']]
        temps = [temps[0],temps[1][0] + str(round(float("0." + temps[1][1]), precision))[1:]]  #temps = ['AAAA-MM-JJ','hh:mm:ss.ms']
        temps[0] = temps[0].split('-')  # temps = ['AAAA','MM','JJ'],['hh:mm:ss.ms']
        temps = ' ' + ' '.join(('/'.join((temps[0][2], temps[0][1], temps[0][0])), temps[1]))
        # temps = 'JJ/MM/AAAA hh:mm:ss.ms'
        return temps

    def open_check_window(self, check_name="", list_checks=("coucou", "test")):
        # open_check_window(check_name: str, list_checks: List[str])
        """Opens the check window by launching all the functions necessary for its proper functioning.
        Be careful, the "OK" button is used to keep the window open. Do not remove it if you do not have a
        solution to fulfill its function.

        :param check_name: [ParamDescription], defaults to [DefaultParamVal]
        :type check_name: str
        :param list_checks: test description
        :type list_checks: list
        """
        window = self.get_check_window(check_name, list_checks)
        window.show()

        print("Fenetre check ouverte", self.get_time_str(precision=6))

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
        print("Color Window lancee")

    @staticmethod
    def change_bg_color(r, g, b):
        cmds.displayRGBColor('background', r, g, b)

    def get_view(self):
        self.view = view.View(self)
        return self.view

    @staticmethod
    def select_item(item_name, *args, **kwargs):
        cmds.select(item_name, *args, **kwargs)

    def get_check_window(self, check_name="", list_checks=("coucou","test")):
        # open_check_window(check_name: str, list_checks: List[str])
        """Opens the check window by launching all the functions necessary for its proper functioning.
        Be careful, the "OK" button is used to keep the window open. Do not remove it if you do not have a
        solution to fulfill its function.

        :param check_name: [ParamDescription], defaults to [DefaultParamVal]
        :type check_name: str
        :param list_checks: test description
        :type list_checks: list
        """
        window = view.CheckWindow(self, check_name, list_checks,
                                  parent=self.view)
        return window

    @staticmethod
    def test_naming_conventions():
        from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
        naming_convention = DEFAULT_NAMING_CONVENTION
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
