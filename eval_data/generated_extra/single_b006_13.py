def is_palindrome(word):
    cleaned = word.lower()
    return cleaned == cleaned[::-1]


def track_result(word, seen=set()):
    seen.add(word)
    return seen


for w in ["level", "python", "Radar"]:
    print(w, is_palindrome(w))
