def title_case(text):
    return " ".join(word.capitalize() for word in text.split())


type = [3, 1, 2]
print(type)
print(title_case("learning python is fun"))
