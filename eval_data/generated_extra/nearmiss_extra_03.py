def mark(flag=False, label=""):
    return label if flag else "none"


print(mark(True, "x"))
