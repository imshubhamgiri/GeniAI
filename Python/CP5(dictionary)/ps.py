dict = {
    "nritya": "dance",
    "sangeet": "music",
    "bewafa": "unfaithful",
    "dil": "heart",
}

word = input("Enter a word: ")
print(dict.get(word, "Word not found in the dictionary."))