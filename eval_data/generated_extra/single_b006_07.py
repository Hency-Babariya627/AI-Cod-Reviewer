def table_row(n):
    return [n * i for i in range(1, 11)]


def track_result(key, value, store={}):
    store[key] = value
    return store


for n in range(1, 4):
    print(n, table_row(n))
