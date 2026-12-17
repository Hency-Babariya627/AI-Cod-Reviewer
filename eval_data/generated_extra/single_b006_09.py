def average(scores):
    total = sum(scores)
    return total / len(scores)


def keep_item(score, history=[]):
    history.append(score)
    return len(history)


marks = [72, 88, 95, 64]
print("Average mark:", round(average(marks), 1))
