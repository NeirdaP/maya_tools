import maya.cmds as cmds
import maya.mel as mel
from functools import partial


class KeyColoring():
    
    def __init__(self):
        
        self.widgets = {'keyColor':[1,0,0], 'breakdownColor':[0,1,0], 'tweenColor':[1,1,0]}
        defaultKeyColor = [1,0,0]
        defaultBreakdownColor = [0,1,0]
        defaultTweenColor = [1,1,0]
        
        
        
        cmds.displayRGBColor('timeSliderKey', defaultKeyColor[0], defaultKeyColor[1], defaultKeyColor[2] )
        cmds.displayRGBColor('timeSliderBreakdown', defaultBreakdownColor[0], defaultBreakdownColor[1], defaultBreakdownColor[2] )
        cmds.displayRGBColor('timeSliderTickDrawSpecial', defaultTweenColor[0], defaultTweenColor[1], defaultTweenColor[2])
        
        self.window_UI(self.widgets['keyColor'], self.widgets['breakdownColor'],self.widgets['tweenColor'])
    
    #changes the key Colors
    def convertKey (self, kind, special, *args):
        sel = cmds.ls(sl=True)
        
        setKeyCheckBoxValue = cmds.checkBox('setKeyCheckBox', q=True, v=True)
        insertKey = cmds.checkBox('insertKeyCheckBox', q=True, v=True)
        time = int(cmds.currentTime(q=True))
        
        cmds.selectKey(clear=True)
        keyCount = cmds.keyframe( query=True, keyframeCount=True, time=(time,time))
        
        
        if keyCount >0:
            if len(sel) > 0:
                
                keys = cmds.selectKey( time=(time,time) )
                if keys > 0:
                        
                    if kind == 'key':
                    	cmds.setKeyframe()
                        mel.eval('timeSliderEditKeys makeKey;')
                        cmds.keyframe(tds= special) #the special variable is a boolean to toggle the tickDrawSpecial which overrides the Key and Breakdown colors if on.
                    elif kind == 'keyT':
                    	cmds.setKeyframe(at='translate')
                    	mel.eval('timeSliderEditKeys makeKey;')
                    	cmds.keyframe(tds= special)
                    elif kind == 'keyR':
                    	cmds.setKeyframe(at='rotate')
                    	mel.eval('timeSliderEditKeys makeKey;')
                    	cmds.keyframe(tds= special)
                    elif kind == 'keyS':
                    	cmds.setKeyframe(at='scale')
                    	mel.eval('timeSliderEditKeys makeKey;')
                    	cmds.keyframe(tds= special)

                    elif kind =='breakdown':
                        cmds.setKeyframe()
                        mel.eval('timeSliderEditKeys makeBreakdown;')
                        cmds.keyframe(tds= special) #the special variable is a boolean to toggle the tickDrawSpecial which overrides the Key and Breakdown colors if on.
                    elif kind == 'breakdownT':
                    	cmds.setKeyframe(at='translate')
                    	mel.eval('timeSliderEditKeys makeBreakdown;')
                    	cmds.keyframe(tds= special)
                    elif kind == 'breakdownR':
                    	cmds.setKeyframe(at='rotate')
                    	mel.eval('timeSliderEditKeys makeBreakdown;')
                    	cmds.keyframe(tds= special)
                    elif kind == 'breakdownS':
                    	cmds.setKeyframe(at='scale') 
                    	mel.eval('timeSliderEditKeys makeBreakdown;')
                    	cmds.keyframe(tds= special)                   

                    elif kind == 'tween':
                    	cmds.setKeyframe()
                    	cmds.keyframe(tds= special)  
                    elif kind == 'tweenT':
                    	cmds.setKeyframe(at='translate')
                    	cmds.keyframe(tds= special)
                    elif kind == 'tweenR':
                    	cmds.setKeyframe(at='rotate')
                    	cmds.keyframe(tds= special)
                    elif kind == 'tweenS':
                    	cmds.setKeyframe(at='scale') 
                    	cmds.keyframe(tds= special) 
            else:
                cmds.warning('No object selected')
        elif keyCount == 0 and setKeyCheckBoxValue == True:
            
            if kind == 'key':
                cmds.setKeyframe(insert=insertKey)
            elif kind == 'keyT':
				mel.eval('timeSliderEditKeys makeKey;')
				cmds.setKeyframe(at='translate')
            elif kind == 'keyR':
				mel.eval('timeSliderEditKeys makeKey;')
				cmds.setKeyframe(at='rotate')
            elif kind == 'keyS':
				mel.eval('timeSliderEditKeys makeKey;')
				cmds.setKeyframe(at='scale')

            elif kind =='breakdown':
            	cmds.setKeyframe(breakdown=True, insert=insertKey)			
            elif kind == 'breakdownT':
            	cmds.setKeyframe(at='translate', breakdown=True, insert=insertKey)	
            	mel.eval('timeSliderEditKeys makeBreakdown;')
            elif kind == 'breakdownR':
            	cmds.setKeyframe(at='rotate', breakdown=True, insert=insertKey)	
            	mel.eval('timeSliderEditKeys makeBreakdown;')
            elif kind == 'breakdownS':
            	cmds.setKeyframe(at='scale', breakdown=True, insert=insertKey)	
            	mel.eval('timeSliderEditKeys makeBreakdown;')		
 

 
            elif kind == 'tween':
            	cmds.setKeyframe(insert=insertKey) 
            	cmds.keyframe(tds= True, time=(time,time)) 
            elif kind == 'tweenT':
            	cmds.setKeyframe(at='translate', insert=insertKey) 
            	cmds.keyframe(tds= True, time=(time,time)) 
            elif kind == 'tweenR':
            	cmds.setKeyframe(at='rotate', insert=insertKey) 
            	cmds.keyframe(tds= True, time=(time,time)) 
            elif kind == 'tweenS':
            	cmds.setKeyframe(at='scale', insert=insertKey) 
            	cmds.keyframe(tds= True, time=(time,time))            	            	

        else:
            cmds.warning('This object has no keys at the current frame.')



    def shortCutTween(self):
        time = int(cmds.currentTime(q=True))
        cmds.selectKey(clear=True)
        cmds.selectKey( time=(time,time) )
        cmds.setKeyframe()
        cmds.keyframe(tds= True)

        
    
    def setColors(self, keyColor, breakdownColor, tweenColor, *args):
        
        cmds.displayRGBColor('timeSliderKey', keyColor[0], keyColor[1], keyColor[2] )
        cmds.displayRGBColor('timeSliderBreakdown', breakdownColor[0], breakdownColor[1], breakdownColor[2] )
        cmds.displayRGBColor('timeSliderTickDrawSpecial', tweenColor[0], tweenColor[1], tweenColor[2])
        
        self.window_UI(keyColor, breakdownColor, tweenColor)
        cmds.deleteUI('colorKey_UI')

        self.widgets['keyColor'] = keyColor
        self.widgets['breakdownColor'] = breakdownColor
        self.widgets['tweenColor'] = tweenColor

        
    def getColors(self, *args):
        
        key = cmds.colorSliderGrp(self.widgets['keyColorButton'], query = True, rgbValue=True)
        breakdown = cmds.colorSliderGrp(self.widgets['breakdownButton'], query = True, rgbValue=True)
        tween = cmds.colorSliderGrp(self.widgets['tweenButton'], query = True, rgbValue=True)
        
        
        self.setColors(key,breakdown,tween)
        
    
    def colorPickerUI(self, *args):
        
        
        
        
        if cmds.window('colorKey_UI', exists = True):
            cmds.deleteUI('colorKey_UI')
        
        self.widgets['window'] = cmds.window('colorKey_UI', title = 'Edit Colors', width = 200, mnb=False,mxb=False, sizeable=False)
        
        self.widgets['mainLayout'] = cmds.columnLayout()
        
        self.widgets['menuBarLayout'] = cmds.menuBarLayout()
        
        cmds.menu( label='Edit' )
        cmds.menuItem( label='Default colors', c = partial(self.setColors, [1,0,0], [0,1,0], [1,1,0]))
        
        
        self.widgets['rowColumnLayout1'] = cmds.rowColumnLayout(nc = 2)
        cmds.text(label = '  ')
        self.widgets['rowColumnLayout'] = cmds.rowColumnLayout(parent = self.widgets['rowColumnLayout1'] )
        
        
        #ColorSliders
        cmds.separator(h=15, style='none')
        cmds.text(label = 'Key Color')
        self.widgets['keyColorButton'] = cmds.colorSliderGrp(rgb=self.widgets['keyColor'],columnWidth=(5, 30))
        
        cmds.separator(h=15, style='none')
        cmds.text(label = 'Breakdown Color')
        self.widgets['breakdownButton'] = cmds.colorSliderGrp(rgb=self.widgets['breakdownColor'],columnWidth=(5, 30))
        
        cmds.separator(h=15, style='none')
        cmds.text(label = 'Tween Color')
        self.widgets['tweenButton'] = cmds.colorSliderGrp(rgb=self.widgets['tweenColor'], columnWidth=(5, 30))
        
        
        cmds.separator(h=15, style='none')
        self.widgets['applyButton'] = cmds.button(w=260, h=50, label = 'Apply', parent = self.widgets['mainLayout'], c= self.getColors)   
        
        cmds.showWindow(self.widgets['window'])
        
    def contact(self, *args):
        cmds.launch(web="http://www.brandanimationstudios.com")
        
    
    def hotKeys(self, *args):
        
        cmds.nameCommand( 'keyColoring_key', stp= 'mel', ann='Key', c='jb_keyColoring_key')
        cmds.hotkey( keyShortcut='1', altModifier=True, name='keyColoring_key' )

        cmds.nameCommand( 'keyColoring_breakdown', stp= 'mel', ann='Breakdown', c='jb_keyColoring_key; jb_keyColoring_breakdown')
        cmds.hotkey( keyShortcut='2', altModifier=True, name='keyColoring_breakdown' )

        cmds.nameCommand( 'keyColoring_tween', stp= 'mel', ann='Tween', c='jb_keyColoring_key; jb_keyColoring_tween')
        cmds.hotkey( keyShortcut='3', altModifier=True, name='keyColoring_tween' )
         
    
    def openHotKeyEditor(*args):
        mel.eval("hotkeyEditor; ")     
    
    def hotKeysOptions(self,*args):


        if cmds.window('hotkeyOptions', exists = True):
            cmds.deleteUI('hotkeyOptions')
                    
        self.widgets['hotkeyOptions'] = cmds.window('hotkeyOptions', sizeable=False, title = 'Hotkey Options')
        
        self.widgets['hotKey_opt_rowColumnLayout'] = cmds.rowColumnLayout()
        
        cmds.separator(h=15, style='none' )
        cmds.text(l='Default hotkeys are: ')
        cmds.separator(h=15, style='none' )
        cmds.text(l='       "alt + 1" for Key            ', font = 'fixedWidthFont')
        cmds.text(l='       "alt + 2" for Breakdown      ', font = 'fixedWidthFont')
        cmds.text(l='       "alt + 3" for Tween          ', font = 'fixedWidthFont')
        
        cmds.separator(h=15, style='none' )
        cmds.separator(h=15, style='in')
        cmds.separator(h=15, style='none' )
        
        cmds.text(l='Python code to make your own Hotkeys')
        
        cmds.separator(h=15, style='none' )
        cmds.text(l='Key')
        cmds.scrollField('keyText',editable=False,nl=2, wordWrap=False,h=50,w=260, ann='Code for "Key" Hotkey', text='import maya.cmds as cmds\ncmds.setKeyframe()',bgc=self.widgets['keyColor'])
        cmds.separator(h=15, style='none' )
        
        cmds.text(l='Breakdown')
        cmds.scrollField('BreakdownText',editable=False,nl=2, wordWrap=False,h=50,w=260, ann='Code for "Breakdown" Hotkey',text='import maya.cmds as cmds\ncmds.setKeyframe(breakdown=1)', bgc=self.widgets['breakdownColor'])
        cmds.separator(h=15, style='none' )
        
        cmds.text(l='Tween')
        cmds.scrollField('tweenText',editable=False, nl=6,wordWrap=False,h=100,w=260, ann='Code for "Tween" Hotkey',\
            text='import maya.cmds as cmds\ncmds.selectKey(clear=1)\nt = int(cmds.currentTime(q=1))\ncmds.setKeyframe()\ncmds.keyframe(tds=1, time=(t,t))', bgc=self.widgets['tweenColor'])
        cmds.separator(h=15, style='none' )
        
        cmds.button(h=50,w=260, l='Hotkey Editor', c=self.openHotKeyEditor)
        
        cmds.showWindow(self.widgets['hotkeyOptions'])

        
        
    def AboutUI(self, *args):
 
        if cmds.window('about_UI', exists = True):
            cmds.deleteUI('about_UI')
        
        self.widgets['window'] = cmds.window('about_UI', title = 'About JB Key Coloring', width = 200, mnb=False,mxb=False, sizeable=False)
        
        self.widgets['mainLayout'] = cmds.columnLayout()
        self.widgets['rowColumnLayout'] = cmds.rowColumnLayout(parent = self.widgets['mainLayout'] )
   
    	cmds.text(label= "")
    	cmds.text(label= "  JB Key Coloring is a simple tool that allows an animator to quickly  ")
    	cmds.text(label= "  and easily change the color of any given key. By default, Maya forces  ")
    	cmds.text(label= "  you to dig through menus and even use scripting to change key colors.  ")
    	cmds.text(label= "  The last thing an animator wants to do is scripting when they are in the  ")
    	cmds.text(label= "middle of animating their keys, breakdowns and tweens.")
    	cmds.text(label= " ")
    
    	cmds.separator(h= 30)
    
    	cmds.text(label="  ")
    	cmds.text(label="Created by Jarom Brand")
    	cmds.text(label="Email - jarom@blufirestudios.com")
    	cmds.text(label="www.brandanimationstudios.com")


        
        cmds.separator(h=15, style='none')
        
        cmds.showWindow(self.widgets['window'])
    
    

    def savePreset(self, *args):
        
        #get Valuse from UI controls
        
      
        KeyColorValue = self.widgets['keyColor']
        breakdownColorValue = self.widgets['breakdownColor']
        tweenColorValue = self.widgets['tweenColor']

        cb1Value = cmds.checkBox(self.widgets['setKeyCheckBox'], q=True, v=True)
        cb2Value = cmds.checkBox(self.widgets['insertKeyCheckBox'], q=True, v=True)
                
        #write to File
        path = cmds.internalVar(upd=True) + 'kC_preset.txt'
        file = open(path, 'w')
        
        #controlType, controlName, Query, Value
        
        
        file.write(str(['button', 'keyColorButton', 'bgc', str(KeyColorValue)]) + '\n')
        file.write(str(['button', 'breakdownButton', 'bgc', str(breakdownColorValue)]) + '\n')
        file.write(str(['button', 'tweenButton', 'bgc', str(tweenColorValue)]) + '\n')
        
        file.write(str(['checkBox', 'setKeyCheckBox', 'v', str(cb1Value)]) + '\n')
        file.write(str(['checkBox', 'insertKeyCheckBox', 'v', str(cb2Value)]) + '\n')
      
        
        file.close()

        
            
    def loadPreset(self, *args):
        
        
        path = cmds.internalVar(upd=True) + 'kC_preset.txt'
        file = open(path, 'r')
        
        for line in file:
            
            controlType = line.partition(',')[0]
            controlType = controlType.translate(None, "\,[]\'")#.translate removes all these characters from controlType
            
            controlName = line.partition(',')[2].partition(",")[0]
            controlName = controlName.translate(None, "\,[]\' ")
            
            queryType = line.partition(',')[2].partition(',')[2].partition(",")[0]
            queryType = queryType.translate(None, "\,[]\'")
            
            

            

            if controlType == 'button':
                
                data = line.rpartition('[')[2]
                data = data.translate(None, "\,[]\'")
                data = data.rstrip('\n')
                
                data = data.split(' ')

                
                commandString = ('cmds.' + controlType + '(self.widgets["' + controlName + '"], edit = True,' + queryType + ' = (' + data[0] + ',' + data [1] + ',' + data[2] + '))' )
                
                widgetsColor = ('self.widgets["' + controlName + '"] = [' + data[0] + ',' + data [1] + ',' + data[2] + ']' )
                #print widgetsColor
                #exec(widgetsColor)
                
                
            
            else:
                data = line.rpartition(',')[2]
                data = data.translate(None, "\,[]\' ")
                commandString = ('cmds.' + controlType + '(self.widgets["' + controlName + '"], edit = True,' + queryType + ' = ' + data + ')' )

            
            #no matter what we build a string and execute it. 
            
            exec(commandString)
        
        

        
            
        key = cmds.button(self.widgets['keyColorButton'], query = True, bgc=True)
        breakdown = cmds.button(self.widgets['breakdownButton'], query = True, bgc=True)
        tween = cmds.button(self.widgets['tweenButton'], query = True, bgc=True)

        cmds.displayRGBColor('timeSliderKey', key[0], key[1], key[2] )
        cmds.displayRGBColor('timeSliderBreakdown', breakdown[0], breakdown[1], breakdown[2] )
        cmds.displayRGBColor('timeSliderTickDrawSpecial', tween[0], tween[1], tween[2])
        
        self.widgets['keyColor'] = key
        self.widgets['breakdownColor'] = breakdown
        self.widgets['tweenColor'] = tween
        
        
            
            
    def window_UI(self, keyColor, breakdownColor, tweenColor,*args):
        height = 20
        
        
        if cmds.dockControl('colorKeyWindow_UI', exists = True) or cmds.window('colorKeyWindow_UI', exists = True):
            cmds.deleteUI('colorKeyWindow_UI')
        
        self.widgets['window_docked'] = cmds.window(h=20)
        self.widgets['mainLayout_docked'] = cmds.columnLayout()
        
        self.widgets['rowColumnLayout_docked'] = cmds.rowColumnLayout(numberOfRows=1)
        
        
        cmds.text(label='Edit    ')
        cmds.popupMenu( button=1 )
        cmds.menuItem(label='Save Presets', c = self.savePreset)
        cmds.menuItem(label='Load Presets', c = self.loadPreset)

        cmds.menuItem(label='Apply Hotkeys',allowOptionBoxes=True, c = self.hotKeys)
        cmds.menuItem( label='Hot Keys Options', optionBox=True, c=self.hotKeysOptions)
        cmds.menuItem(label='Color Preferences', c = self.colorPickerUI)
        
        
        cmds.text(label='Help    ')
        cmds.popupMenu( button=1 )
        cmds.menuItem( label='About', c = self.AboutUI)
        cmds.menuItem( label='Contact', c = self.contact )

        
        self.widgets['keyColorButton'] = cmds.button('keyButton', label= 'Key', h=height, w = 75, bgc=keyColor, c = partial(self.convertKey, 'key', False))
        self.widgets['keyColorTButton'] = cmds.button('keyTButton', label= 'T', h=height, w = 20, bgc=keyColor, c = partial(self.convertKey, 'keyT', False))
        self.widgets['keyColorRButton'] = cmds.button('keyRButton', label= 'R', h=height, w = 20, bgc=keyColor, c = partial(self.convertKey, 'keyR', False))
        self.widgets['keyColorSButton'] = cmds.button('keySButton', label= 'S', h=height, w = 20, bgc=keyColor, c = partial(self.convertKey, 'keyS', False))
        self.widgets['breakdownButton'] = cmds.button('breakdownButton',label= 'Breakdown', h=height, w = 75, bgc=breakdownColor, c = partial(self.convertKey, 'breakdown', False))
        self.widgets['breakdownTButton'] = cmds.button('breakdownTButton',label= 'T', h=height, w = 20, bgc=breakdownColor, c = partial(self.convertKey, 'breakdownT', False))
        self.widgets['breakdownRButton'] = cmds.button('breakdownRButton',label= 'R', h=height, w = 20, bgc=breakdownColor, c = partial(self.convertKey, 'breakdownR', False))
        self.widgets['breakdownSButton'] = cmds.button('breakdownSButton',label= 'S', h=height, w = 20, bgc=breakdownColor, c = partial(self.convertKey, 'breakdownS', False))
        self.widgets['tweenButton'] = cmds.button('tweenButton', label= 'Tween', h=height, w = 75, bgc=tweenColor, c = partial(self.convertKey, 'tween', True))
        self.widgets['tweenTButton'] = cmds.button('tweenTButton', label= 'T', h=height, w = 20, bgc=tweenColor, c = partial(self.convertKey, 'tweenT', True))
        self.widgets['tweenRButton'] = cmds.button('tweenRButton', label= 'R', h=height, w = 20, bgc=tweenColor, c = partial(self.convertKey, 'tweenR', True))
        self.widgets['tweenSButton'] = cmds.button('tweenSButton', label= 'S', h=height, w = 20, bgc=tweenColor, c = partial(self.convertKey, 'tweenS', True))
        cmds.text(label='    ')
        self.widgets['setKeyCheckBox'] = cmds.checkBox('setKeyCheckBox', v=True, label="Set Keys")
        self.widgets['insertKeyCheckBox'] = cmds.checkBox('insertKeyCheckBox', v=False, label="Insert Key")
        
        
        cmds.dockControl('colorKeyWindow_UI', area='bottom', allowedArea='all', content = self.widgets['window_docked'], label = 'JB Key Coloring')
        

class KeyColoringWindow(KeyColoring):

    
    def window_UI(self, keyColor, breakdownColor, tweenColor, *args):
        height = 20
        

        if cmds.dockControl('colorKeyWindow_UI', exists = True) or cmds.window('colorKeyWindow_UI', exists = True):
            cmds.deleteUI('colorKeyWindow_UI')
        
        self.widgets['window'] = cmds.window('colorKeyWindow_UI',title = 'JB Key Coloring', mnb=False, mxb=False, sizeable=False)
        
        self.widgets['mainLayout'] = cmds.columnLayout(h = height)
        self.widgets['rowColumnLayout'] = cmds.rowColumnLayout(h=height, numberOfRows=1)

        cmds.text(label='Edit    ')
        cmds.popupMenu( button=1 )
        
        cmds.menuItem(label='Save Presets', c = self.savePreset)
        cmds.menuItem(label='Load Presets', c = self.loadPreset)
        
        cmds.menuItem(label='Apply Hotkeys',allowOptionBoxes=True, c = self.hotKeys)
        cmds.menuItem( label='Hot Keys Options', optionBox=True, c=self.hotKeysOptions)
        cmds.menuItem(label='Color Preferences', c = self.colorPickerUI)

     
        cmds.text(label='Help    ')
        cmds.popupMenu( button=1 )
        cmds.menuItem( label='About', c = self.AboutUI)
        cmds.menuItem( label='Contact', c = self.contact )
        



        self.widgets['keyColorButton'] = cmds.button('keyButton', label= 'Key', h=height, w = 75, bgc=keyColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'key', False))
        self.widgets['keyColorTButton'] = cmds.button('keyTButton', label= 'T', h=height, w = 20, bgc=keyColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'keyT', False))
        self.widgets['keyColorRButton'] = cmds.button('keyRButton', label= 'R', h=height, w = 20, bgc=keyColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'keyR', False))
        self.widgets['keyColorSButton'] = cmds.button('keySButton', label= 'S', h=height, w = 20, bgc=keyColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'keyS', False))
        self.widgets['breakdownButton'] = cmds.button('breakdownButton',label= 'Breakdown', h=height, w = 75, bgc=breakdownColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'breakdown', False))
        self.widgets['breakdownTButton'] = cmds.button('breakdownTButton',label= 'T', h=height, w = 20, bgc=breakdownColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'breakdownT', False))
        self.widgets['breakdownRButton'] = cmds.button('breakdownRButton',label= 'R', h=height, w = 20, bgc=breakdownColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'breakdownR', False))
        self.widgets['breakdownSButton'] = cmds.button('breakdownSButton',label= 'S', h=height, w = 20, bgc=breakdownColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'breakdownS', False))
        self.widgets['tweenButton'] = cmds.button('tweenButton', label= 'Tween', h=height, w = 75, bgc=tweenColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'tween', True))
        self.widgets['tweenTButton'] = cmds.button('tweenTButton', label= 'T', h=height, w = 20, bgc=tweenColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'tweenT', True))
        self.widgets['tweenRButton'] = cmds.button('tweenRButton', label= 'R', h=height, w = 20, bgc=tweenColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'tweenR', True))
        self.widgets['tweenSButton'] = cmds.button('tweenSButton', label= 'S', h=height, w = 20, bgc=tweenColor, parent = self.widgets['rowColumnLayout'], c = partial(self.convertKey, 'tweenS', True))

        cmds.text(label='    ')
        self.widgets['setKeyCheckBox'] = cmds.checkBox('setKeyCheckBox', v=True, label="Set Keys")
        self.widgets['insertKeyCheckBox'] = cmds.checkBox('insertKeyCheckBox', v=False, label="Insert Key")
        
        
        
        
        
        cmds.showWindow(self.widgets['window'])






