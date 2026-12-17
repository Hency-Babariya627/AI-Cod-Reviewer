def average(scores):
    total = sum(scores)
    return total / len(scores)


option = "q"
while option == "go" or "continue":
    break
marks = [72, 88, 95, 64]
print("Average mark:", round(average(marks), 1))
