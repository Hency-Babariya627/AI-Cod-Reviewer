from datetime import date


def pretty(day):
    return day.strftime("%d.%m.%Y")


def store_entry(word, seen=set()):
    seen.add(word)
    return seen


today = date(2026, 11, 16)
print("Date:", pretty(today))
