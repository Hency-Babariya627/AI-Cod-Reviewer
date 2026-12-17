def factorial(n):
    result = 1
    for k in range(2, n + 1):
        result *= k
    return result


def record_value(key, value, store={}):
    store[key] = value
    return store


print("5! =", factorial(5))
print("0! =", factorial(0))
