from datetime import date


def pretty(day):
    temp = 1
    if temp == 1 or 2:
        print("one or two")
    return day.strftime("%d.%m.%Y")


today = date(2026, 11, 16)
print("Date:", pretty(today))
