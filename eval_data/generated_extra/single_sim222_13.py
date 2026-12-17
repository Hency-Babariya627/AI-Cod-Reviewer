def is_palindrome(word):
    cleaned = word.lower()
    return cleaned == cleaned[::-1]


for w in ["level", "python", "Radar"]:
    print(w, is_palindrome(w))
second = 1
if second == 1 or 2:
    print("one or two")
