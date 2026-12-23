counts={}
with open("auth.log", "r") as f:
	for line in f:
		if 'FAILED' in line:
			parts = line.strip().split()
			user = parts[3].split('=')[1]
			if user in counts:
				counts[user] +=1
			else:
				counts[user] = 1


with open("user_report.txt", "w") as out:
	out.write("FAILED LOGINS BY USER\n")
	out.write("=====================\n")
	for user, tries in counts.items():
		out.write(f"{user}: {tries} failed logins\n")
	out.write(f"Total failed logins: {sum(counts.values())}\n")

print("Successfully saved")
