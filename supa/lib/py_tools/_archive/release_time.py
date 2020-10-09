

def get_release_time():
	from time import gmtime, strftime
	current_time_offset = 2
	hourInt = int(strftime("%H", gmtime()))+current_time_offset
	hourStr = str(hourInt)
	release_time = strftime("%Y_%m_%d__"+hourStr+"_%M_%S", gmtime())

	return release_time