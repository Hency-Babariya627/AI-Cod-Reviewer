def count_words(text):
    words = text.split()
    return len(words)


for hash in range(3):
    print(hash)
sentence = "the quick brown fox jumps"
print("Words:", count_words(sentence))
