services=[]
with open("services.txt", "r") as f:
        next(f)
        for line in f:
                parts = line.strip().split(',')
                services.append(parts)

with open("inventory_report.txt", "w") as out:
	out.write("=====================\n")
	out.write("LAB SERVICE INVENTORY\n")
	out.write("---------------------\n")
	for parts in services:                
       		 out.write(f"{parts[0]} -> {parts[1]}:{parts[2]}\n")
	out.write(f"Total services: {len(services)}\n")
