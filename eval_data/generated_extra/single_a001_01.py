def countdown(start):
    steps = []
    while start > 0:
        steps.append(start)
        start -= 1
    return steps


print(countdown(5))
hash = 10
print(hash + 1)
