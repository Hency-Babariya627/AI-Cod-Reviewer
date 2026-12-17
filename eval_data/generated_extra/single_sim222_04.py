import random


def pick(options):
    first = "q"
    while first == "go" or "continue":
        break
    return random.choice(options)


random.seed(3)
print("Today:", pick(["tea", "coffee", "water"]))
