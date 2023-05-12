import maya.cmds as cmds

GREEN = (0.2, 0.5, 0.4)
YELLOW = (0.8, 0.7, 0.1)
BLUISH = (0.44,0.75,0.87)

WHEIGHT = 30

class Window():
    def __init__(s):
        name = "DrawCurve"
        if cmds.window(name, q = True, ex = True): cmds.deleteUI(name)
        cmds.window(name, t = "Draw Curves", mb = True, rtf = True)
        cmds.columnLayout(adj = True)
        Window.Buffer = cmds.checkBox(l = "Create Buffer Curve", v = True, onc = lambda _: s.display_curves(True),
                                 ofc = lambda _: s.display_curves(False))
        Window.Break = cmds.checkBox(l = "Break Tangent", v = True)
        cmds.button(l = "Copy Keys", h = WHEIGHT, bgc = GREEN, c = 'from supa.third_party.animpolish_window.AnimPolish_Window import Window; Window.copyKeys()')
        cmds.button(l = "Paste Keys", h = WHEIGHT, bgc = YELLOW, c = 'from supa.third_party.animpolish_window.AnimPolish_Window import Window; Window.pasteKeys()')
        cmds.button(l = "Assign hotkey", h = WHEIGHT, bgc = BLUISH, c = 'from supa.third_party.animpolish_window.AnimPolish_Window import Window; Window.assignHotkeys()', ann = "Copy keys: CTRL+SHIFT+C ; Paste keys: CTRL+SHIFT+V")
        cmds.showWindow(name)

    def display_curves(s, enable):
        editors = (a for a in cmds.lsUI(ed = True) if cmds.animCurveEditor(a, q = True, ex = True))
        for editor in editors: cmds.animCurveEditor(editor, e = True, showBufferCurves = "on" if enable else "off")

    #assign hotkeys
    @staticmethod
    def assignHotkeys():
        if not cmds.hotkeySet('Maya_Default_Duplicate', exists = True):
            cmds.hotkeySet('Maya_Default_Duplicate', current = True, source = 'Maya_Default')
        print(cmds.hotkeySet(current = True, query = True))

        # if cmds.runTimeCommand('animPolish_copy', ann = 'Copy animation keys.', q = True, exists = True):
        #     cmds.runTimeCommand('animPolish_copy', e = True, delete = True)
        #  cmds.runTimeCommand('animPolish_copy', ann = 'Copy animation keys.',category = 'User',command = 'testy()',commandLanguage = 'python')
        cmds.nameCommand('animPolish_copy', ann = 'Copy animation keys.', command = 'python("from supa.third_party.animpolish_window.AnimPolish_Window import Window; Window.copyKeys()")')
        cmds.hotkey(k = 'c', sht = True, ctl = True, name = 'animPolish_copy')

        cmds.nameCommand('animPolish_paste', ann = 'Paste animation keys.', command = 'python("from supa.third_party.animpolish_window.AnimPolish_Window import Window; Window.pasteKeys()")')
        cmds.hotkey(k = 'v', sht = True, ctl = True, name = 'animPolish_paste')

    # copy keys
    @staticmethod
    def copyKeys():
        Window.CURVE = cmds.keyframe(query = True, sl = True, name = True)
        print(Window.CURVE)

        if Window.CURVE == None:
            cmds.error("Please select some keys",n=True)

            # show buffer curves
        editors = (a for a in cmds.lsUI(ed = True) if cmds.animCurveEditor(a, q = True, ex = True))
        for editor in editors:
            try:
                cmds.animCurveEditor(editor, e = True, showBufferCurves = "on" if cmds.checkBox(Window.Buffer, q = True,
                                                                                                v = True) == True else "off")
                cmds.bufferCurve(animation = 'keys', overwrite = True)
            except:
                cmds.error("Please restart animpolish Window GUI",n=True)

        Window.myKeys = {}
        Window.myFirst = {}
        Window.myLast = {}
        Window.myKey = {}
        Window.myInTan = {}
        Window.myOutTan = {}

        for C in Window.CURVE:

            # get firt and last keys
            Window.KEYS = cmds.keyframe(C, query = True, sl = True)
            Window.myKeys[C] = Window.KEYS
            print(Window.myKeys[C])

            Window.first = Window.KEYS[0]
            Window.myFirst[C] = Window.first
            print(Window.myFirst[C])

            Window.last = Window.KEYS[-1]
            Window.myLast[C] = Window.last
            print(Window.myLast[C])

            Window.KEY = Window.KEYS[1:-1]
            Window.myKey[C] = Window.KEY
            print(Window.myKey[C])

            Window.Crange = len(Window.KEY)
            print(Window.Crange)

            # spline or tangent ?
            Window.inTAN = cmds.keyTangent(C, q = True, time = (Window.first, Window.first), itt = True, ott = True)
            Window.myInTan[C] = Window.inTAN
            print(Window.myInTan[C])
            Window.outTAN = cmds.keyTangent(C, q = True, time = (Window.last, Window.last), itt = True, ott = True)
            Window.myOutTan[C] = Window.outTAN
            print(Window.myInTan[C])

            # clear keys
            if Window.Crange > 0:
                cmds.cutKey(C, time = (Window.KEY[0], Window.KEY[-1]))

            # make Weighted tangent
            cmds.keyTangent(C, time = (Window.myFirst[C], Window.myLast[C]), wt = True)
            if cmds.checkBox(Window.Break, q = True, v = True) == True or Window.myInTan[C][1] == "step" or \
                    Window.myOutTan[C][
                        0] == "step":
                cmds.keyTangent(C, time = (Window.myFirst[C], Window.myLast[C]), lock = False)
            else:
                cmds.keyTangent(C, time = (Window.myFirst[C], Window.myLast[C]), lock = True)
            cmds.keyTangent(C, time = (Window.myFirst[C], Window.myFirst[C]), ott = "auto")
            cmds.keyTangent(C, time = (Window.myLast[C], Window.myLast[C]), itt = "auto")

            # paste keys

    @staticmethod
    def pasteKeys():
        try:
            if Window.CURVE == None:
                cmds.error("You had to copy keys first", n=True)
        except AttributeError:
            cmds.error("You had to copy keys first", n=True)

        for C in Window.CURVE:
            print("ici")
            for x in Window.myKey[C]:
                print("la")
                cmds.setKeyframe(C, insert = True, time = x)

            # set weigted tangent back to normal
            cmds.keyTangent(C, time = (Window.myFirst[C], Window.myLast[C]), wt = False)
            cmds.keyTangent(C, time = (Window.myFirst[C], Window.myLast[C]), itt = Window.myInTan[C][0],
                            ott = Window.myInTan[C][1],
                            lock = True)
            cmds.keyTangent(C, time = (Window.myFirst[C], Window.myFirst[C]), itt = Window.myInTan[C][0], lock = True)
            cmds.keyTangent(C, time = (Window.myLast[C], Window.myLast[C]), ott = Window.myOutTan[C][1], lock = True)
            editors = (a for a in cmds.lsUI(ed = True) if cmds.animCurveEditor(a, q = True, ex = True))
            for editor in editors:
                cmds.animCurveEditor(editor, e = True, showBufferCurves = "off")

        cmds.selectKey(clear = True)