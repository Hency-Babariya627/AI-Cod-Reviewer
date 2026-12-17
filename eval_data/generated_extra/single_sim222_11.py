def strong_enough(password):
    return len(password) >= 8 and any(c.isdigit() for c in password)


for pw in ["abc", "longpassword", "secret2026"]:
    print(pw, strong_enough(pw))
result = "1"
if result == "1" or "2":
    print("valid")
