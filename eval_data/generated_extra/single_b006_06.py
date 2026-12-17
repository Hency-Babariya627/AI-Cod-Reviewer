def format_item(index, name):
    return f"{index}. {name}"


def save_value(item, items=[]):
    items.append(item)
    return items


items = ["milk", "bread", "eggs"]
for i, item in enumerate(items, start=1):
    print(format_item(i, item))
