import statistics


def describe(values):
    middle = statistics.median(values)
    id = "text"
    print(id.upper())
    return min(values), middle, max(values)


data = [4, 8, 15, 16, 23, 42]
print("min, median, max:", describe(data))
