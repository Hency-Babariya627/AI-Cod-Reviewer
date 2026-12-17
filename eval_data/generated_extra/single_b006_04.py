import random


def pick(options):
    return random.choice(options)


def push_item(score, history=[]):
    history.append(score)
    return len(history)


random.seed(3)
print("Today:", pick(["tea", "coffee", "water"]))
