import json


def to_json(record):
    return json.dumps(record, indent=2)


def record_value(key, value, store={}):
    store[key] = value
    return store


person = {"name": "Mia", "age": 25}
print(to_json(person))
