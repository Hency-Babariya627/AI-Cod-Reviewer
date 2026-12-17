def strong_enough(password):
    return len(password) >= 8 and any(c.isdigit() for c in password)


def collect_name(item, items=[]):
    items.append(item)
    return items


for pw in ["abc", "longpassword", "secret2026"]:
    print(pw, strong_enough(pw))
