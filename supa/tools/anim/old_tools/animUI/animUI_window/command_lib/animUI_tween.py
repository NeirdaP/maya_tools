# TWEEN MACHINE
import maya.cmds as cmds
import maya.mel as mel

class tween:
    def checkSel(self, value):
        sel = cmds.ls(sl=True)
        if sel:
            self.doTween(sel, value)

    def doTween(self, selection, pourcent):
        currentTime = cmds.currentTime(q=True)

        attributes = cmds.channelBox('mainChannelBox', q=True, sma=True)
        if attributes:
            curves = []
            for attr in attributes:
                for anim in selection:
                    animAttr = '%s.%s' % (anim, attr)
                    if not cmds.objExists(animAttr):
                        continue
                    tmp = cmds.keyframe(animAttr, q=True, name=True)
                    if not tmp:
                        continue
                    curves += tmp
        else:
            curves = cmds.keyframe(selection, q=True, name=True)
        cmds.waitCursor(state=True)
        try:
            if curves is None:
                curves = []
            for curve in curves:
                timePrev     = cmds.findKeyframe(curve, which='previous')
                timeNext     = cmds.findKeyframe(curve, which='next')
                in_tan_prev  = cmds.keyTangent(curve, time=(timePrev,), q=True, itt=True)[0]
                out_tan_prev = cmds.keyTangent(curve, time=(timePrev,), q=True, ott=True)[0]
                in_tan_next  = cmds.keyTangent(curve, time=(timeNext,), q=True, itt=True)[0]
                out_tan_next = cmds.keyTangent(curve, time=(timeNext,), q=True, ott=True)[0]
                in_tan_new   = out_tan_prev
                out_tan_new  = in_tan_next

                if "fixed" in [in_tan_prev, out_tan_prev, in_tan_next, out_tan_next]:
                    in_tan_new  = cmds.keyTangent(q=True, g=True, itt=True)[0]
                    out_tan_new = cmds.keyTangent(q=True, g=True, ott=True)[0]
                elif out_tan_next == "step":
                    out_tan_new = out_tan_next

                value_prev = cmds.keyframe(curve, time=(timePrev,), q=True, valueChange=True)[0]
                value_next = cmds.keyframe(curve, time=(timeNext,), q=True, valueChange=True)[0]
                value_new  = value_prev + ((value_next - value_prev) * pourcent)

                cmds.setKeyframe(curve, t=(currentTime,), v=value_new,
                               ott=out_tan_new)
                if in_tan_new != "step":
                    cmds.keyTangent(curve, t=(currentTime,), itt=in_tan_new)
        except:
            raise
        finally:
            cmds.waitCursor(state=False)
            cmds.currentTime(currentTime)
            mel.eval("global string $gMainWindow;")
            windowname = mel.eval("$temp = $gMainWindow")
            cmds.setFocus(windowname)