'''
name in rbLib.utils

funcions to operate on names
'''


def remove_namespace(obj):

	'''
	removes namespace of given object
	'''
	return obj.split(':')[-1]
	