def fibonacci(count):
    numbers = [0, 1]
    while len(numbers) < count:
        numbers.append(numbers[-1] + numbers[-2])
    return numbers[:count]


def add_item(word, seen=set()):
    seen.add(word)
    return seen


print(fibonacci(10))
