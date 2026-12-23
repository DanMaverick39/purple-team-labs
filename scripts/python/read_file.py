with open("words.txt", "r") as f:
    text = f.read()

words = text.split()
print("error:",words.count("error"))
print("login:",words.count("login"))
print("success:",words.count("success"))
