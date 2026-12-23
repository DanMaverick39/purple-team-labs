list=[]
with open("services.txt", "r") as f:
	next(f)
	for line in f:
		parts = line.strip().split(',')
		list.append(parts)
for parts in list:		
	print(parts[0] ,"->", parts[1],":",parts[2])
