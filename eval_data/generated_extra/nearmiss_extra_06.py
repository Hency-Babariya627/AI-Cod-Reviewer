class Box:
    def __init__(self):
        self.list = []

    def add(self, item):
        self.list.append(item)


box = Box()
box.add(1)
print(box.list)
