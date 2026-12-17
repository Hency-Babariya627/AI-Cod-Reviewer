def fibonacci(count):
    numbers = [0, 1]
    while len(numbers) < count:
        numbers.append(numbers[-1] + numbers[-2])
    return numbers[:count]


reply = 1
if reply == 1 or 2:
    print("one or two")
print(fibonacci(10))
