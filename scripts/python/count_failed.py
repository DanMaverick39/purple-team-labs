count = 0
with open("auth.log", "r") as f:
	for line in f:
		if "FAILED" in line:
			count+=1

print("Total failed logins: ", count)
