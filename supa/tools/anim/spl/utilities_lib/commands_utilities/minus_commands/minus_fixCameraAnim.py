import maya.cmds

class minus_fixCameraAnim:
    def __init__(self):
        self.camera    = 'CAMS:CGCam:id001:ForAnim:craneMain_anim'
        self.focus_cam = 'CAMS:CGCam:id001:ForAnim:FocusPoint_anim'

    def get_timeline(self):
        start_fr = maya.cmds.playbackOptions(q=True, min=True)
        end_fr   = maya.cmds.playbackOptions(q=True, max=True)
        return [start_fr, end_fr]

    def check_keysOutTimeline(self, timeline, obj):
        all_keys = maya.cmds.keyframe(obj, q=True)
        keys_bef = []
        keys_aft = []
        for key in all_keys:
            if key < timeline[0]:
                keys_bef.append(key)
            elif key > timeline[1]:
                keys_aft.append(key)
            else:
                pass

        return list(set(keys_bef)), list(set(keys_aft))


    def run(self):
        print('\n//////////////////////////////')
        print('///    FIX CAMERA ANIM     ///')
        print('//////////////////////////////')

        if not maya.cmds.objExists(self.camera):
            maya.cmds.warning('There is no camera named  "%s"  in the scene.\nENDING WORK' % (self.camera,))
            return

        timeline = self.get_timeline()
        print('Timeline :    %s  >  %s' % (timeline[0], timeline[1]))

        print('\n\nCleaning ANIM on   :    %s' % (self.camera,))
        self.delete_anim_keys(timeline, self.camera)
        print('\n\nCleaning ANIM on   :    %s' % (self.focus_cam,))
        self.delete_anim_keys(timeline, self.focus_cam)

        print('\n>> FIX CAMERA ANIM  -  DONE')
        print('//////////////////////////////')

    def delete_anim_keys(self, timeline, obj):
        keys_bef, keys_aft = self.check_keysOutTimeline(timeline, obj)

        if not keys_bef and not keys_aft:
            print('\nNo unwanted keys on %s.\nENDING WORK.' % (obj))
            return

        if keys_bef:
            print('\nFound anim keys before frame %s' % (timeline[0],))
            min_key = keys_bef[0]
            if len(keys_bef) > 1:
                min_key = min(keys_bef)
            print('Deleting keys from frames [%s, %s]' % (min_key, timeline[0] - 1.0))

            maya.cmds.cutKey(obj, t=(min_key, timeline[0] - 1.0), cl=True)
        if keys_aft:
            print('\nFound anim keys after frame %s' % (timeline[1],))
            max_key = keys_aft[0]
            if len(keys_aft) > 1:
                max_key = max(keys_aft)
            print('Deleting keys from frames [%s, %s]' % (timeline[1] + 1.0, max_key))

            maya.cmds.cutKey(obj, t=(timeline[1] + 1.0, max_key), cl=True)



    def get_message(self):
        message  = 'FIX CAMERA ANIM\n'

        timeline = self.get_timeline()
        message += '\nTimeline valide ?     %s  >  %s' %  (timeline[0], timeline[1])
        message += '\nSinon [Apply Montage Ranges]\n'

        keys_bef1, keys_aft1 = self.check_keysOutTimeline(timeline, self.camera)
        keys_bef2, keys_aft2 = self.check_keysOutTimeline(timeline, self.focus_cam)

        if keys_bef1 or keys_bef2:
            message += '\nCles d\'anim AVANT la premiere frame de rendu'
        if keys_aft1 or keys_aft2:
            message += '\nCles d\'anim APRES la derniere frame de rendu'

        if keys_bef1 or keys_aft1 or keys_bef2 or keys_aft2:
            message += '\n\n\n[ERROR] Il faut cleaner les cles d\'anim de \n\n%s' % (self.camera)


        return message
