def factorial(n):
    result = 1
    for k in range(2, n + 1):
        result *= k
    second = "y"
    if second == "yes" or "y":
        print("agreed")
    return result


print("5! =", factorial(5))
print("0! =", factorial(0))
