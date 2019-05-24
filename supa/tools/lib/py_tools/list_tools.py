def compare_attribute_lists(attr_list1, attr_list2):
    message = ''
    if not attr_list1:
        message += "\n- attr_list1 is empty"

    if attr_list1 and attr_list2:
        length1 = len(attr_list1)
        length2 = len(attr_list2)

        # Check list lengths
        message += '\n\nlist length...'
        if length1 != length2:
            message += (
                "\n- The Amount of entries in attr_list1 ({})"
                " doesn't match the aount of attr_list2 ({})."
                .format(length1, length2)
            )

        # Check name correspondence
        message += '\n\nname and order correspondence...'
        i = 0
        for attr1, attr2 in zip(attr_list1, attr_list2):
            if attr1 != attr2:
                message += (
                    "\n- attr number {} from list 1 ({}) "
                    "doesn't match the same from list 2 ({})"
                    .format(i, attr1, attr2)
                )
            i += 1

        message += '\n\nname correspondence...'
        for attr1 in attr_list1:
            if attr1 not in attr_list2:
                message += (
                    "\n- attr {} has no equal among attr_list2 "
                    .format(attr1)
                )
        for attr2 in attr_list2:
            if attr2 not in attr_list1:
                message += (
                    "\n- attr {} has no equal among attr_list1 "
                    .format(attr2)
                )
    print message
