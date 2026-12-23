with open("words.txt", "r") as f:
    text = f.read()

words = text.split()
word = input("Enter a word to search: ")
if word in words:
	print(word, words.count(word))
else:
	print("Word not found")
