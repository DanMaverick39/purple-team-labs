import sys

counts = {}
threshold = int(sys.argv[2])
event_types = sys.argv[1].strip().split(",")
file = "authz.log"

try:
    with open("authz.log", "r") as f:
        for line in f:
            for event in event_types:
                if event in line:
                    parts = line.strip().split()
                    ip = parts[-1].split("=")[1]
                    if event not in counts:
                        counts[event] = {}
                    if ip not in counts[event]:
                        counts[event][ip] = 0
                    counts[event][ip] += 1
except FileNotFoundError:
	print(f"Error: {file} not found.")
	sys.exit(1)

with open("report.txt", "w") as out:
    for event in counts:
        out.write(f"{event} LOGIN REPORT\n")
        out.write("-------------------------\n")
        for ip, total in counts[event].items():
            out.write(f"{ip} : {total} {event} logins\n")
            if total >= threshold:
                out.write(f"  ⚠ ALERT: {ip} exceeded threshold ({threshold})\n")
        out.write(f"Total {event} logins: {sum(counts[event].values())}\n\n")
for event in event_types:
	print(f"Scan complete. {sum(counts[event].values())} {event} events found across {len(counts[event])} IP addresses.")
