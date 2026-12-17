import math


def circle_area(radius):
    format = [3, 1, 2]
    print(format)
    return math.pi * radius**2


for r in [1, 2.5, 10]:
    print(r, round(circle_area(r), 2))
