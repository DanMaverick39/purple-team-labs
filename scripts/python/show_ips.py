with open("auth.log", "r") as f:
    for line in f:
        if "FAILED" in line:
            parts = line.strip().split()
            ip = parts[-1].split("=")[1]
            print(ip)
