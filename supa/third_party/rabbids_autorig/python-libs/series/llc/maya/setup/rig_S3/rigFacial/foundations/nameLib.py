'''
Created on 22 juil. 2014

@author: ogeorges
'''
import re

from uas.common.ui.qt_abstraction import QProgressBar

import maya.cmds as cmds
import sortLib


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class NameParser(object):
    '''
    Class to work on the name of the object
    The rules are:
                    max 3 tokens by name, [prefix_]baseName[index][_suffix[variante]]
                    The suffix is used for the location, it is written in upperCase, if we need more information, use the lowerCamelCase baseName to add them, ex: baseNameUp01
                    The prefix is use to describe the use of the object, ex: sk, ro, c, j, hook etc.
                    The baseName in lowerCamelCase is the name of the object with eventually an index ex: sk_joint01_L, sk_joint02_L etc.
    '''
    tokensSeparator = '_'

    def __init__(self, name=None):
        '''
        Constructor
        '''
        self._name = ''
        self._shortName = ''
        self._namespace = ''
        self._path = ''
        self._prefix = ''
        self._suffix = ''
        self._index = ''
        self._baseName = ''

        self.setName(name)

    def setName(self, name):
        """
        Initialize the class
        """
        self._name = ''
        self._shortName = ''
        self._namespace = ''
        self._path = ''
        self._prefix = ''
        self._suffix = ''
        self._index = ''
        self._baseName = ''

        if isinstance(name, (str, unicode)):
            self._name = name
            self._shortName = self._name.rsplit('|', 1)[-1].rsplit(':', 1)[-1]
            # Retreive the namespace
            #
            nameTokens = self._name.rsplit('|', 1)[-1].rsplit(':', 1)
            if len(nameTokens) > 1:
                self._namespace = nameTokens[0]
            # Retreive the path
            #
            nameTokens = self._name.rsplit('|', 1)
            if len(nameTokens) > 1:
                self._path = nameTokens[0]
            # retreive the name different tokens
            #
            self.nameTokens()

    @classmethod
    def getTokensSeparator(cls):
        '''
        Method to get the tokens separator
        '''
        return NameParser.tokensSeparator

    @staticmethod
    def retreiveIndex(strName):
        '''
        Given a string, retreive the digits at the end, if no index return an empty string
        '''
        index = ''
        if isinstance(strName, (str, unicode)):
            searchResult = re.compile(r'(\d+)$').search(strName)
            if searchResult:
                index = searchResult.group(0)
        return index

    @staticmethod
    def validateToken(token, tokenType):
        '''
        Method to validate the different tokens of a name that can be build as follow:
        The different tokens are separated by the char '_'
        validName = [prefix_]baseName[index][_suffix[variante]]
        The prefix is use to define the use of an object, it must containt only lowerCase char and no digits
        The baseName is the name of the object, in lowerCamelCase, followed by an optionnal index
        The suffix is use for the object location and can be L or R but any suffix that starts with an uppercase char is ok, the suffix can be followed by optionnal
        digits to represent variants
        '''
        validToken = False
        if isinstance(token, (str, unicode)):
            if isinstance(tokenType, str):
                if tokenType == 'prefix':
                    if token.isalpha() and token.islower():  # Check if all is in lowerCase and there is no digits in this token
                        validToken = True
                elif tokenType == 'baseName':
                    if token[0:1].islower():  # Check if the first letter is in lowerCase
                        validToken = True
                elif tokenType == 'suffix':
                    if not token[0:1].isdigit() and token[0:1].isupper():  # Check if the first letter is in upperCase
                        validToken = True
                else:
                    raise ValueError('[validateToken] Invalid token type name supplied')
            else:
                raise ValueError('[validateToken] Invalid token type supplied')
        else:
            raise ValueError('[validateToken] Invalid token supplied')

        return validToken

    def nameTokens(self):
        '''
        Method that will retreive the prefix, baseName, index and suffix
        '''
        tokens = self._shortName.split(NameParser.tokensSeparator)
        tokensCount = len(tokens)
        if tokensCount == 1:
            self._baseName = tokens[0]
            if self._baseName != '':
                self._index = NameParser.retreiveIndex(self._baseName)  # Call a static method
                if len(self._index):
                    self._baseName = self._baseName.replace(self._index, '')
        elif tokensCount == 3:  # Case of one prefix, the baseName and the suffix
            for token in tokens:
                if NameParser.validateToken(token, 'prefix') and self._prefix == '':  # Check if all is in lowerCase and there is no digits in this token
                    self._prefix = token
                elif NameParser.validateToken(token, 'baseName') and self._baseName == '':  # Check if the first letter is in lowerCase
                    self._baseName = token
                elif NameParser.validateToken(token, 'suffix') and self._suffix == '':  # A location suffix start with an upperCase (with perhaps an index if the object is part of a rig with multi instances
                    self._suffix = token
                else:
                    cmds.warning('[nameTokens] Unable to determine token type {0}'.format(token))
            # search the end digits
            #
            if self._baseName != '':
                self._index = NameParser.retreiveIndex(self._baseName)
                if len(self._index):
                    self._baseName = self._baseName.replace(self._index, '')
        elif tokensCount > 3:  # Case where the naming convention is not respected
            tmpTokens = []
            tmpTokens.append(tokens[0])
            tmpTokens.append('_'.join(tokens[1:-1]))
            tmpTokens.append(tokens[-1])
            for token in tmpTokens:
                if NameParser.validateToken(token, 'prefix') and self._prefix == '':  # Check if all is in lowerCase and there is no digits in this token
                    self._prefix = token
                elif NameParser.validateToken(token, 'baseName') and self._baseName == '':  # Check if the first letter is in lowerCase
                    self._baseName = token
                elif NameParser.validateToken(token, 'suffix') and self._suffix == '':  # A location suffix start with an upperCase (with perhaps an index if the object is part of a rig with multi instances
                    self._suffix = token
                else:
                    cmds.warning('[nameTokens] Unable to determine token type {0}'.format(token))
            # search the end digits
            #
            if self._baseName != '':
                self._index = NameParser.retreiveIndex(self._baseName)
                if len(self._index):
                    self._baseName = self._baseName.replace(self._index, '')
        elif tokensCount == 2:
            if NameParser.validateToken(tokens[1], 'suffix'):  # There is a vaid suffix (with perhaps an index if the object is part of a rig with multi instances
                self._suffix = tokens[1]
                if NameParser.validateToken(tokens[0], 'baseName'):
                    self._baseName = tokens[0]
                    # search the end digits
                    #
                    self._index = NameParser.retreiveIndex(self._baseName)
                    if len(self._index):
                        self._baseName = self._baseName.replace(self._index, '')
            else:  # Case where there is no suffix but a prefix and a baseName
                if NameParser.validateToken(tokens[0], 'prefix'):
                    self._prefix = tokens[0]
                if NameParser.validateToken(tokens[1], 'baseName'):
                    self._baseName = tokens[1]
                    # search the end digits
                    #
                    self._index = NameParser.retreiveIndex(tokens[1])
                    if len(self._index):
                        self._baseName = self._baseName.replace(self._index, '')
        else:
            cmds.warning('[nameTokens] Unable to determine name {0} tokens, too much tokens: {1}'.format(self._shortName, tokensCount))

    def getShortName(self):
        '''
        Method to get the shorName of an object
        '''
        return self._shortName

    def getNamespace(self):
        '''
        Method to get the namespace
        '''
        return self._namespace

    def getPath(self):
        '''
        Method to get the path
        '''
        return self._path

    def getNamePrefix(self):
        '''
        Method to get the prefix of the object
        '''
        return self._prefix

    def setNamePrefix(self, newPrefix):
        """
        Method to set the prefix of the name
        :param newPrefix: The new prefix
        """
        if self.validateToken(newPrefix, 'prefix'):
            if self._prefix:
                self._shortName = self._shortName.replace(self._prefix, newPrefix, 1)
            else:
                self._shortName = newPrefix + self.tokensSeparator + self._shortName

            self._prefix = newPrefix

            if self._namespace:
                self._name = self._namespace + ':' + self._shortName
            else:
                self._name = self._shortName

        return self._name

    def getNameSuffix(self):
        '''
        Method to get the suffix of the object
        '''
        return self._suffix

    def setNameSuffix(self, newSuffix):
        """
        Method to set the suffix of the name
        :param newSuffix: The new suffix
        """
        if self.validateToken(newSuffix, 'suffix'):
            baseName = self._baseName
            if self._index:
                baseName += self._index

            if not self._prefix:
                self._shortName = baseName + self.tokensSeparator + newSuffix
            else:
                self._shortName = self._prefix + self.tokensSeparator + baseName + self.tokensSeparator + newSuffix

            self._suffix = newSuffix

            if self._namespace:
                self._name = self._namespace + ':' + self._shortName
            else:
                self._name = self._shortName

        return self._name

    def getNameIndex(self):
        '''
        Method to get the index of the object
        '''
        return self._index

    def getBaseName(self):
        '''
        Method to get the baseName of the object
        '''
        return self._baseName

    def getName(self):
        '''
        Method to get the name of the object
        '''
        return self._name

    def getNameWithoutPrefix(self):
        """
        Get the shortName without useCode
        """
        getNameWithoutPrefix = ''
        shortName = self.getShortName()
        prefix = self.getNamePrefix()
        if prefix:
            getNameWithoutPrefix = shortName.replace((prefix + self.getTokensSeparator()), '')
        else:
            getNameWithoutPrefix = shortName

        return getNameWithoutPrefix

    def getNameWithoutSuffix(self):
        """
        Get the shortName without useCode
        """
        getNameWithoutSuffix = ''
        shortName = self.getShortName()
        suffix = self.getNameSuffix()
        if suffix:
            getNameWithoutSuffix = shortName.replace((self.getTokensSeparator() + suffix), '')
        else:
            getNameWithoutSuffix = shortName

        return getNameWithoutSuffix


def isValidObjectName(name):
    '''
    Check if a name is a valid Maya name
    '''
    result = False
    regularExpression = '[a-zA-Z_][a-zA-Z0-9_]*'
    if isinstance(name, basestring):
        if ('' != name) and ('' != regularExpression):
            matchObj = re.match(regularExpression, name)
            if matchObj:
                result = True

    return result


def setLabelsToJoints(joints, verbose=False):
    '''
    Set the label of the joints based on their name
    '''
    if isinstance(joints, list):
        for joint in joints:
            nodeType = cmds.nodeType(joint)
            if 'joint' == nodeType:
                if verbose:
                    print('Labelize joint:{0}'.format(joint))

                baseName = NameParser(joint).getBaseName()
                index = NameParser(joint).getNameIndex()
                suffix = NameParser(joint).getNameSuffix()
                if verbose:
                    print('\tbaseName:{0}'.format(baseName))
                    print('\tindex:{0}'.format(index))
                    print('\tsuffix:{0}'.format(suffix))

                try:
                    cmds.setAttr(('%s.type' % joint), 18)  # Other
                    cmds.setAttr(('%s.otherType' % joint), ('{0}{1}'.format(baseName, index)), type='string')  # Other type
                    if 'L' == suffix:
                        cmds.setAttr(('%s.side' % joint), 1)
                    elif 'R' == suffix:
                        cmds.setAttr(('%s.side' % joint), 2)
                    else:
                        cmds.setAttr(('%s.side' % joint), 0)  # Center
                except:
                    continue
            else:
                cmds.warning('[setLabelsToJoints] Node {0} is not a joint'.format(joint))
    else:
        raise ValueError('[setLabelsToJoints] A list of joints must be supplied')


def filterByName(pattern, items=None):
    '''
    '''
    filteredItems = []
    if not isinstance(items, (list, tuple)):
        return filteredItems

    for item in items:
        matched = re.search(pattern, shortName(item))
        if matched:
            filteredItems.append(item)

    return filteredItems


def nameWithoutNamespace(name):
    '''
    Remove the namespace from a name, if it's a long name, the path will be kept
    '''
    np = namespace(name)
    nameWithoutNamespace = name.replace(np, '')
    return nameWithoutNamespace


def nameWithoutPath(name):
    '''
    Remove the path from a name
    '''
    return name.rsplit('|', 1)[-1]


def shortName(name):
    '''
    remove the path and the namespace from a name
    '''
    return nameWithoutPath(nameWithoutNamespace(name))


def namespace(name):
    '''
    get the namespace of a name
    '''
    nameNoPath = nameWithoutPath(name)
    namespace = ':'.join(nameNoPath.split(':')[:-1]) + ':'

    return namespace


def namePath(name):
    '''
    get the path from a long name passed
    '''
    return name.rsplit('|', 1)[0] + '|'


def getValidLocationSuffixes():
    return ['', 'L', 'R', '']


def getValidInverseLocationSuffixes():
    return ['', 'R', 'L', '']


def isValidSuffixLocation(suffix):
    return (suffix in getValidLocationSuffixes())


def getValidLocations():
    return ['none', 'left', 'right', 'middle']


def getValidInverseLocations():
    return ['none', 'right', 'left', 'middle']


def isValidLocation(location):
    return (location in getValidLocations())


def suffixToLocation(suffix):
    '''
    '''
    validLocationsSuffixes = getValidLocationSuffixes()
    validLocations = getValidLocations()

    location = ''
    if suffix in validLocationsSuffixes:
        idx = validLocationsSuffixes.index(suffix)
        location = validLocations[idx]

    return location


def locationToSuffix(location):
    '''
    '''
    suffix = ''
    if not isValidLocation(location):
        return suffix

    validLocations = getValidLocations()
    validLocationSuffixes = getValidLocationSuffixes()
    idx = validLocations.index(location)
    return validLocationSuffixes[idx]


def inverseLocationSuffix(suffix):
    '''
    '''

    if not isValidSuffixLocation(suffix):
        return ''

    validInverseLocationSuffixes = getValidInverseLocationSuffixes()
    validInverseLocations = getValidInverseLocations()

    location = suffixToLocation(suffix)
    inverseLoc = inverseLocation(location)
    idx = validInverseLocations.index(inverseLoc)
    return validInverseLocationSuffixes[idx]


def inverseLocation(location):
    '''
    '''
    validLocations = getValidLocations()
    idx = validLocations.index(location)
    validInverseLocations = getValidInverseLocations()
    return validInverseLocations[idx]


def isStringDigit(val):
    """
    """
    if isinstance(val, basestring):
        isDigit = re.compile("^(\-|\+)?[0-9\.]*(e(\-|\+)?[0-9\.]*)?$")
        if isDigit.match(val):
            return True
        else:
            return False
    else:
        return False


def buildNewName(name, nameVariant='', newPrefix=None):
    """
    Build a new name based on the rig nomenclature with a variant, and an eventual new prefix
    :param str name: Input name
    :param str namevariant: Name variant
    :param str newPrefix: New prefix
    :return: The new name
    :rtyp: str
    """
    newName = ''
    if isinstance(name, basestring) and isinstance(nameVariant, basestring):
        nameVariant = nameVariant[:1].upper() + nameVariant[1:]
        nameParser = NameParser(name)

        prefix = nameParser.getNamePrefix()
        baseName = nameParser.getBaseName()
        index = nameParser.getNameIndex()
        suffix = nameParser.getNameSuffix()
        separator = nameParser.getTokensSeparator()

        if newPrefix and isinstance(newPrefix, basestring):
            if len(newPrefix):
                newPrefix = newPrefix.replace('_', '').lower()  # to be sure the nomenclature is respected
                prefix = newPrefix + separator
            else:
                prefix = newPrefix
        else:
            if prefix:
                prefix = prefix + separator

        if suffix:
            suffix = separator + suffix

        if not isinstance(nameVariant, basestring):
            nameVariant = ''

        newName = prefix + baseName + nameVariant + index + suffix

    return newName


def levenshtein(s1, s2):
    if len(s1) < len(s2):
        return levenshtein(s2, s1)

    # len(s1) >= len(s2)
    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1  # j+1 instead of j since previous_row and current_row are one character longer
            deletions = current_row[j] + 1  # than s2
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def nodesMatcher(sourceNodes, destinationNodes, method, criterias, verbose=False, progressBar=None):
    """
    Proceed to a matching and fill a matching dictionnary, the matching is done based on the name of the nodes and the criterias
    :param sourceNodes: The source list of nodes
    :param destinationNodes: The destination list of nodes
    :param method
    :param criterias: criterias = ['Short name', 'No prefix name', 'No suffix name', 'Base name']
    :param progressBar: QProgressbar
    """
    matching = {}
    matchingScores = {}

    validMethods = ['Nomenclature', 'Distance Levenshtein']
    if method not in validMethods:
        raise ValueError('[nodesMatcher] Invalid method {0}'.format(method))
        return matching

    if method == validMethods[0]:
        validCriteriasPriority = [2, 4, 8, 16]
        validCriterias = ['Short name', 'No prefix name', 'No suffix name', 'Base name']

        if isinstance(criterias, basestring) and criterias.lower() == 'all':
            criterias = validCriterias
        elif not criterias or not isinstance(criterias, (tuple, list)):
            return matching

        criteriasPriority = []
        criterias = list(set(criterias) & set(validCriterias))
        if not criterias:
            raise ValueError('[nodesMatcher] Invalid criterias supplied')

        for criteria in criterias:
            criteriasPriority.append(validCriteriasPriority[validCriterias.index(criteria)])

        criterias = sortLib.sortIntWeightedArray(criterias, criteriasPriority)

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(len(sourceNodes))
        progressBar.setVisible(True)
        progressBar.setFormat('Matching %p%')

    # Name parsing class initialization
    #
    np = NameParser()
    for i, sourceNode in enumerate(sourceNodes):
        if method == 'Distance Levenshtein':
            sourceMatched = matching.keys()
            destMatched = matching.values()

        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)

        np.setName(sourceNode)
        sourceShortName = np.getShortName()
        sourceNameWithoutPrefix = np.getNameWithoutPrefix()
        sourceNameWithoutSuffix = np.getNameWithoutSuffix()
        sourceBaseName = np.getBaseName()
        sourceIndex = np.getNameIndex()
        if sourceIndex:
            sourceBaseName += sourceIndex

        if verbose:
            print 'source node: ' + sourceNode

        for destinationNode in destinationNodes:
            np.setName(destinationNode)

            if method == 'Distance Levenshtein':
                destinationNameShortName = np.getShortName()
                d = levenshtein(sourceShortName, destinationNameShortName)
                if d == 0:
                    if sourceNode not in sourceMatched:
                        matching[sourceNode] = destinationNode
                        break

            elif method == 'Nomenclature':
                sourceMatched = matching.keys()
                destMatched = matching.values()
                match = False
                for criteria in criterias:
                    if verbose:
                        print '\tcriteria: ' + criteria
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setFormat('Matching node {0} criteria: {1} %p%'.format(sourceNode, criteria))

                    if criteria == 'Short name':
                        destinationNameShortName = np.getShortName()
                        if verbose:
                            print '\t\tTry: ' + sourceShortName + ' on ' + destinationNode
                        if sourceShortName == destinationNameShortName:
                            actualScore = validCriteriasPriority[validCriterias.index(criteria)]
                            match = True
                            if verbose and match:
                                print '\t\tMatched !!'

                    elif criteria == 'No prefix name':
                        destinationNameWithoutPrefix = np.getNameWithoutPrefix()
                        if verbose:
                            print '\t\tTry: ' + sourceNameWithoutPrefix + ' on ' + destinationNode
                        if sourceNameWithoutPrefix == destinationNameWithoutPrefix:
                            actualScore = validCriteriasPriority[validCriterias.index(criteria)]
                            match = True
                            if verbose and match:
                                print '\t\tMatched !!'

                    elif criteria == 'No suffix name':
                        destinationNameWithoutSuffix = np.getNameWithoutSuffix()
                        if verbose:
                            print '\t\tTry: ' + sourceNameWithoutSuffix + ' on ' + destinationNode
                        if sourceNameWithoutSuffix == destinationNameWithoutSuffix:
                            actualScore = validCriteriasPriority[validCriterias.index(criteria)]
                            match = True
                            if verbose and match:
                                print '\t\tMatched !!'

                    elif criteria == 'Base name':
                        destinationBaseName = np.getBaseName()
                        destinationIndex = np.getNameIndex()
                        if destinationIndex:
                            destinationBaseName += destinationIndex

                        if verbose:
                            print '\t\tTry: ' + sourceBaseName + ' on ' + destinationNode
                        if sourceBaseName == destinationBaseName:
                            actualScore = validCriteriasPriority[validCriterias.index(criteria)]
                            match = True
                            if verbose and match:
                                print '\t\tMatched !!'

                    if match is True:
                        if sourceNode not in sourceMatched:
                            if destinationNode not in destMatched:
                                matching[sourceNode] = destinationNode
                                matchingScores[sourceNode] = actualScore
                                break
                            else:
                                match = False  # we continue until we can match something before the end of the list
                        else:
                            lastScore = matchingScores[sourceNode]
                            if actualScore < lastScore:
                                matching[sourceNode] = destinationNode
                                matchingScores[sourceNode] = actualScore
                                break
                            else:
                                match = False  # we continue until we can match something before the end of the list

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    return matching
