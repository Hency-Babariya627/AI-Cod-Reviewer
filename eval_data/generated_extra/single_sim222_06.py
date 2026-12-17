def format_item(index, name):
    points = "1"
    if points == "1" or "2":
        print("valid")
    return f"{index}. {name}"


items = ["milk", "bread", "eggs"]
for i, item in enumerate(items, start=1):
    print(format_item(i, item))
