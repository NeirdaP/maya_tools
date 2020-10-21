# -*- coding: utf-8 -*-
'''
Created on 19 févr. 2016

@author: ogeorges
'''
from functools import partial
from maya import cmds
from maya.OpenMayaUI import MQtUtil
from os import path

from uas.common.ui.qt_abstraction import Qt
from uas.common.ui.qt_abstraction import QWidget, QMainWindow, QButtonGroup, QDoubleSpinBox, QAbstractSlider, \
    QSlider, QSpinBox, QAbstractSpinBox
import shiboken2 as shiboken

from foundations import guiLib
from foundations.guiLib import QtUtils, Ressources
from sliderGroup import Ui_SliderGroup


__author__ = 'Olivier Georges'
__copyright__ = 'Copyright (C) 2015 - UBISOFT MOTION PICTURES'
__maintainer__ = 'Olivier Georges'
__email__ = 'olivier.georges@ubisoft.com'
__status__ = 'Alpha 0.1'
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class SliderGroupUI(QWidget, Ui_SliderGroup, QtUtils):
    '''
    Class that represent the global slider widget
    '''
    def __init__(self, parent=None,
                 groupBoxTitle='Slider group', sliderName='sliderGroup',
                 decimals=2, minimum=.0, maximum=100.00, value=100.0, singleStep=1.0, pageStep=10.0,
                 otherSliders=None):
        """
        :param QWidget parent: The widget parent.
        :param groupBoxTitle: The title of this global slider.
        :param float decimals: The decimals of this slider.
        :param float minimum: The minimum value for this slider.
        :param float maximum: The maximum value for this slider.
        :param float singleStep: When the user uses the arrows to change the spin box or slider's value the value will be incremented/decremented by the amount of the singleStep.
        :param float pageStep: When the user uses the PageUp or PageDown to change the spin box or slider's value the value will be incremented/decremented by the amount of the pageStep.
        :param otherSliders: The list of sliders that will be drive by the global slider.
        """
        parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QWidget.__init__(self, parent)
        self.setupUi(self)
        if isinstance(parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        self.setAttribute(Qt.WA_DeleteOnClose)
        # Variable initialisation
        #
        self.groupBoxTitle = groupBoxTitle
        self.sliderName = sliderName
        self.decimals = max(0, decimals)
        self.minimum = min(minimum, maximum)
        self.oldMinimum = self.minimum
        self.maximum = max(minimum, maximum)
        self.value = max(min(value, self.maximum), self.minimum)
        self.singleStep = min(singleStep, pageStep)
        self.pageStep = max(singleStep, pageStep)

        self.sliderMult = 10 ** self.decimals

        self.otherSliderDatas = {}
        self.otherSlidersMinimumValue = .0
        self.otherSlidersMaximumValue = .0

        self.setOtherSliders(otherSliders)

        self.sliderMode = 'Relative'
        self.pressed = False
        # UI Update
        #
        self.groupBox.setTitle(groupBoxTitle)

        self.iconsPath = path.join(path.dirname(__file__), "icons")
        self.ressource = Ressources(self.iconsPath)
        # self.pushButtonRefresh.setIcon(self.ressource.icon('refreshEnable'))

        self.sliderModeButtonGroup = QButtonGroup(self)
        self.sliderModeButtonGroup.setObjectName('sliderModeButtonGroup')
        self.sliderModeButtonGroup.addButton(self.radioButtonAbsolute)
        self.sliderModeButtonGroup.addButton(self.radioButtonRelatif)
        self.sliderModeButtonGroup.setExclusive(True)
        # slider/spinBox initialisations
        #
        self.doubleSpinBox.setDecimals(self.decimals)
        self.doubleSpinBox.setMinimum(self.minimum)
        self.doubleSpinBox.setMaximum(self.maximum)
        self.doubleSpinBox.setSingleStep(self.singleStep)

        self.horizontalSlider.setMinimum(int(self.minimum * self.sliderMult))
        self.horizontalSlider.setMaximum(int(self.maximum * self.sliderMult))
        self.horizontalSlider.setValue(int(self.doubleSpinBox.value() * self.sliderMult))
        self.horizontalSlider.setSingleStep(int(self.singleStep * self.sliderMult))
        self.horizontalSlider.setPageStep(int(self.pageStep * self.sliderMult))

        # Callbacks
        #
        self.horizontalSlider.sliderPressed.connect(self.sliderPressedCallback)
        self.horizontalSlider.sliderReleased.connect(self.sliderReleasedCallback)
        self.horizontalSlider.sliderMoved.connect(partial(self.sliderMovedCallback, self.doubleSpinBox))
        # self.horizontalSlider.valueChanged.connect(partial(self.sliderValueChangedCallback))
        self.horizontalSlider.actionTriggered.connect(partial(self.sliderActionTriggeredCallback))

        self.doubleSpinBox.valueChanged.connect(partial(self.doubleSpinBoxValueChangedCallback, self.horizontalSlider))

        self.sliderModeButtonGroup.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.sliderModeButtonGroup, 'sliderMode', self))
        self.sliderModeButtonGroup.buttonClicked.connect(partial(self.buttonGroupClickedCallback, self.sliderModeButtonGroup))
        self.sliderModeButtonGroup.buttonClicked.connect(self.sliderModeButtonClickedCallback)
        self.restoreButtonGroupCheck(self.sliderModeButtonGroup, defaultIdChecked=self.sliderModeButtonGroup.id(self.radioButtonRelatif))

        # self.pushButtonRefresh.clicked.connect(self.refreshOtherSliderDatasCallback)

    def __del__(self):
        '''
        Destructor
        '''
        # print('Removing callback for the {0} driven sliders'.format(len(self.otherSliderDatas)))
        for sliderId in self.otherSliderDatas:
            sliderObject = self.otherSliderDatas[sliderId]['SliderObject']
            callBack = self.otherSliderDatas[sliderId]['Callback']

            sliderObject.valueChanged.disconnect(callBack)
            print('Removing callback on "valueChanged" for the driven slider id {0}'.format(sliderId))
            if isinstance(sliderObject, QSlider):
                sliderObject.rangeChanged.disconnect(callBack)
                print('Removing callback on "rangeChanged" for the driven slider id {0}'.format(sliderId))

    def closeEvent(self, *args):
        '''
        Capture the close event of the widget
        '''
        self.__del__()

    def setDecimals(self, decimals=2):
        """
        Set the number of decimal for this slider.
        :param float decimals: Number of decimals.
        """
        self.decimals = max(0, decimals)
        self.sliderMult = 10 ** self.decimals
        self.doubleSpinBox.setDecimals(decimals)
        self.horizontalSlider.setMinimum(int(self.minimum * self.sliderMult))
        self.horizontalSlider.setMaximum(int(self.maximum * self.sliderMult))
        self.horizontalSlider.setSingleStep(int(self.singleStep * self.sliderMult))
        self.horizontalSlider.setPageStep(int(self.pageStep * self.sliderMult))

    def getDecimals(self):
        """
        Return the decimals of this slider
        """
        return self.decimals

    def setMinimum(self, minimum=.0):
        """
        Set the minimum for this slider.
        :param float minimum: Minimum.
        """
        self.minimum = min(minimum, self.maximum)
        self.doubleSpinBox.setMinimum(self.minimum)
        self.horizontalSlider.setMinimum(int(self.minimum * self.sliderMult))

    def getMinimum(self):
        """
        Return the minimum of this slider
        """
        return self.minimum

    def setMaximum(self, maximum=100.0):
        """
        Set the maximum for this slider.
        :param float maximum: Maximum.
        """
        self.maximum = max(maximum, self.minimum)
        self.doubleSpinBox.setMaximum(self.maximum)
        self.horizontalSlider.setMaximum(int(self.maximum * self.sliderMult))

    def getMaximum(self):
        """
        Return the maximum of this slider
        """
        return self.maximum

    def setValue(self, value):
        """
        Set the value of the slider
        :param value: Set the value of the slider
        """
        self.value = max(min(value, self.maximum), self.minimum)
        self.doubleSpinBox.setValue(self.value)

    def setSingleStep(self, singleStep=1.0):
        """
        Set the value of singleStep. When the user uses the arrows to change the slider’s value the value will be incremented/decremented by the amount of singleStep
        :param float singleStep: The value of singleStep
        """
        self.singleStep = singleStep
        self.doubleSpinBox.setSingleStep(self.singleStep)
        self.horizontalSlider.setSingleStep(int(self.singleStep * self.sliderMult))

    def getSingleStep(self):
        """
        Return the singleStep of this slider
        """
        return self.singleStep

    def setPageStep(self, pageStep=10.0):
        """
        Set the value of pageStep. When the user uses the PageUp or PageDown to change the slider’s value the value will be incremented/decremented by the amount of pageStep
        :param float singleStep: The value of singleStep
        """
        self.pageStep = pageStep
        self.horizontalSlider.setPageStep(int(self.pageStep * self.sliderMult))

    def getPageStep(self):
        """
        Return the pagestep of this slider
        """
        return self.pageStep

    def setOtherSliders(self, otherSliders=None):
        """
        Register new sliders to be driven by the global slider
        :param otherSliders: list of other sliders
        """
        if isinstance(otherSliders, (list, tuple)):
            for otherSlider in otherSliders:
                if isinstance(otherSlider, (QSlider, QAbstractSpinBox)):
                    datas = {}
                    datas['SliderObject'] = otherSlider
                    datas['Minimum'] = otherSlider.minimum()
                    datas['Value'] = otherSlider.value()
                    datas['Maximum'] = otherSlider.maximum()
                    sliderId = id(otherSlider)
                    callback = partial(self.refreshOtherSliderDataCallback, otherSlider)
                    datas['Callback'] = callback
                    otherSlider.valueChanged.connect(callback)
                    if isinstance(otherSlider, QSlider):
                        otherSlider.rangeChanged.connect(callback)

                    self.otherSliderDatas[sliderId] = datas

            self.refreshOtherSlidersRange()

    def getOtherSliders(self):
        """
        Return the sliders driven
        """
        otherSliders = []
        for sliderId in self.otherSliderDatas:
            sliderObject = self.otherSliderDatas[sliderId]['SliderObject']
            if shiboken.isValid(sliderObject):
                otherSliders.append(sliderObject)
        return otherSliders

    def refreshOtherSlidersRange(self):
        """
        Refresh the minimun and maximum values of the sliders after a mode change or a slider setValue of the driven sliders
        """
        self.otherSlidersMinimumValue = .0
        self.otherSlidersMaximumValue = .0
        if self.sliderMode == 'Absolute':
            minimumValues = []
            maximumValues = []
            for sliderId in self.otherSliderDatas:
                sliderObject = self.otherSliderDatas[sliderId]['SliderObject']
                if shiboken.isValid(sliderObject):
                    self.otherSliderDatas[sliderId]['Minimum'] = sliderObject.minimum()
                    minimumValues.append(self.otherSliderDatas[sliderId]['Minimum'])
                    self.otherSliderDatas[sliderId]['Maximum'] = sliderObject.maximum()
                    maximumValues.append(self.otherSliderDatas[sliderId]['Maximum'])

            if minimumValues:
                self.otherSlidersMinimumValue = min(minimumValues)

            if maximumValues:
                self.otherSlidersMaximumValue = max(maximumValues)
        elif self.sliderMode == 'Relative':
            for sliderId in self.otherSliderDatas:
                sliderObject = self.otherSliderDatas[sliderId]['SliderObject']
                if shiboken.isValid(sliderObject):
                    currentMinimum = self.otherSliderDatas[sliderId]['Minimum'] - self.otherSliderDatas[sliderId]['Value']
                    currentMaximum = self.otherSliderDatas[sliderId]['Maximum'] - self.otherSliderDatas[sliderId]['Value']
                    if currentMinimum < self.otherSlidersMinimumValue:
                        self.otherSlidersMinimumValue = currentMinimum
                    if currentMaximum > self.otherSlidersMaximumValue:
                        self.otherSlidersMaximumValue = currentMaximum

        self.setMinimum(self.otherSlidersMinimumValue)
        self.setMaximum(self.otherSlidersMaximumValue)

    def refreshOtherSliderDatasCallback(self):
        """
        Update the otheSliders datas
        """
        inValidIds = []
        for sliderId in self.otherSliderDatas:
            sliderObject = self.otherSliderDatas[sliderId]['SliderObject']
            if shiboken.isValid(sliderObject):
                self.otherSliderDatas[sliderId]['Minimum'] = sliderObject.minimum()
                self.otherSliderDatas[sliderId]['Value'] = sliderObject.value()
                self.otherSliderDatas[sliderId]['Maximum'] = sliderObject.maximum()
            else:
                inValidIds.append(sliderId)

        if inValidIds:
            for invalidId in inValidIds:
                self.otherSliderDatas.pop(invalidId)

        self.refreshOtherSlidersRange()

    def refreshOtherSliderDataCallback(self, sliderObject=None, *args):
        """
        This callback is used each time a value changed is done on a slave slider
        :param sliderObject: The the python object
        """
        if self.pressed:
            return
        if sliderObject and shiboken.isValid(sliderObject):
            sliderId = id(sliderObject)
            if sliderId in self.otherSliderDatas:
                sliderObject = self.otherSliderDatas[sliderId]['SliderObject']
                print 'Refreshing', sliderObject.objectName()
                self.otherSliderDatas[sliderId]['Minimum'] = sliderObject.minimum()
                self.otherSliderDatas[sliderId]['Value'] = sliderObject.value()
                self.otherSliderDatas[sliderId]['Maximum'] = sliderObject.maximum()

                self.refreshOtherSlidersRange()

    def getSliderMode(self):
        """
        Return the mode of the slider relative or absolute
        """
        return self.sliderMode

    def sliderPressedCallback(self):
        '''
        Called each time the slider is pressed
        '''
        self.pressed = True

    def sliderReleasedCallback(self):
        '''
        Called each time the slider is released
        '''
        self.pressed = False

    def sliderModeButtonClickedCallback(self, *args):
        '''
        Called after a slider mode changed
        '''
        self.refreshOtherSlidersRange()
        self.setValue(.0)

    def sliderValueChangedCallback(self, value=0):
        """
        Called when the value of the slider is changed
        :param value: The current value
        """
        # print 'slider value changed: ', value
        pass

    def sliderActionTriggeredCallback(self, action):
        """
        This signal is emitted when the slider action action is triggered
        :param action: The action to be triggered
        """
        print 'slider action triggered: ', action

    def sliderMovedCallback(self, doubleSpinBox=None, position=0):
        '''
        '''
        # print 'sliderMoved: ', position
        for sliderId in self.otherSliderDatas:
            sliderObject = self.otherSliderDatas[sliderId]['SliderObject']
            if shiboken.isValid(sliderObject):
                if self.sliderMode == 'Relative':
                    newValue = self.otherSliderDatas[sliderId]['Value'] + (position / self.sliderMult)
                else:
                    newValue = position / self.sliderMult

                if newValue < self.otherSliderDatas[sliderId]['Minimum']:
                    newValue = self.otherSliderDatas[sliderId]['Minimum']

                if newValue > self.otherSliderDatas[sliderId]['Maximum']:
                    newValue = self.otherSliderDatas[sliderId]['Maximum']

                sliderObject.setValue(newValue)
                # print 'NewValue for', objectId, ': ', newValue

        if isinstance(doubleSpinBox, QDoubleSpinBox):
            doubleSpinBox.setValue(position / self.sliderMult)
            # print 'SpinBox value: ', (position / self.sliderMult)

    def doubleSpinBoxValueChangedCallback(self, slider=None, value=.0):
        '''
        '''
        release = False
        if not self.pressed:
            self.pressed = True
            release = True

        for sliderId in self.otherSliderDatas:
            sliderObject = self.otherSliderDatas[sliderId]['SliderObject']
            if shiboken.isValid(sliderObject):
                if self.sliderMode == 'Relative':
                    newValue = self.otherSliderDatas[sliderId]['Value'] + value
                else:
                    newValue = value

                if newValue < self.otherSliderDatas[sliderId]['Minimum']:
                    newValue = self.otherSliderDatas[sliderId]['Minimum']

                if newValue > self.otherSliderDatas[sliderId]['Maximum']:
                    newValue = self.otherSliderDatas[sliderId]['Maximum']

                sliderObject.setValue(newValue)
                # print 'NewValue for', objectId, ': ', newValue

        if isinstance(slider, QAbstractSlider):
            slider.setValue(value * self.sliderMult)

        if release:
            self.pressed = False


def otherSliders(count=10, minMaxRange=(0, 100), randomOnRange=False, randomOnValue=True, returnSliders=True):
    """
    Use to debug the class
    """
    import PySide.QtGui as QtGui
    import PySide.QtCore as QtCore
    from random import randint
    parent = shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
    widget = QtGui.QWidget(parent)
    widget.setWindowFlags(Qt.Window)
    widget.setWindowTitle('Other Sliders')
    widget.show()
    vLayout = QtGui.QVBoxLayout(widget)
    otherSliders = []
    for i in range(max(1, count)):
        hLayout = QtGui.QHBoxLayout()
        if randomOnRange:
            minimum, maximum = randint(minMaxRange[0], 0), randint(0, minMaxRange[1])
        else:
            minimum, maximum = minMaxRange

        labelMin = QtGui.QLabel(widget)
        labelMin.setText(unicode(minimum))
        labelMax = QtGui.QLabel(widget)
        labelMax.setText(unicode(maximum))

        slider = QtGui.QSlider(widget)
        slider.setObjectName('Slider{0}'.format(i))
        slider.setOrientation(QtCore.Qt.Horizontal)
        slider.setMaximum(minimum)
        slider.setMaximum(maximum)
        if randomOnValue:
            value = randint(minimum, maximum)
        else:
            value = 0

        spinBox = QSpinBox(widget)
        spinBox.setObjectName('SpinBox{0}'.format(i))
        spinBox.setMaximum(minimum)
        spinBox.setMaximum(maximum)

        slider.valueChanged.connect(spinBox.setValue)
        spinBox.valueChanged.connect(slider.setValue)

        slider.setValue(value)

        labelName = QtGui.QLabel(widget)
        labelName.setText(slider.objectName())

        hLayout.addWidget(labelName)
        hLayout.addWidget(labelMin)
        hLayout.addWidget(slider)
        hLayout.addWidget(labelMax)
        hLayout.addWidget(spinBox)

        vLayout.addLayout(hLayout)

        width = widget.width()
        height = widget.minimumSizeHint().height()
        widget.resize(width, height)

        if returnSliders:
            otherSliders.append(slider)
        else:
            otherSliders.append(spinBox)

    return otherSliders



