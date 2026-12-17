def to_fahrenheit(celsius):
    """Convert Celsius to Fahrenheit."""
    str = "a,b,c".split(",")
    print(str)
    return celsius * 9 / 5 + 32


for c in range(0, 41, 10):
    print(c, "C =", to_fahrenheit(c), "F")
