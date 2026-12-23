# Week 6: MITRE ATT&CK, Windows Fundamentals and Security Monitoring

**Author:** Dan | **Environment:** Kali Linux VM for the scripting work; my own Windows laptop for the Windows fundamentals day

---

## Monday: Introduction to MITRE ATT&CK

ATT&CK is a large, structured knowledge base built from real-world observed attacker behaviour. It is organized on two main levels:

- **Tactics:** the attacker's goal at that stage. This is the "why".
- **Techniques:** the specific methods used to achieve that goal. This is the "how".

**Testing ATT&CK against my own IDOR finding**

- **T1068 (Exploitation for Privilege Escalation) did not fit.** It describes exploiting a software bug to run unintended code and gain SYSTEM or root power. In my IDOR case nothing broke and no unintended code ran. The application worked exactly as written; it just never checked who owned the record.
- **T1190 (Exploit Public-Facing Application) fit loosely.** DVWA is a public-facing vulnerable application. But ATT&CK does not describe the specific flaw type. IDOR is catalogued one level down, in OWASP (A01, Broken Access Control) and CWE (CWE-639), which ATT&CK points to instead of duplicating.

## Tuesday: Windows security fundamentals

- **Users and groups:** `net user` lists the accounts on the machine, and `net user <username>` shows details for one account, including its group memberships.
- **Permissions:** Windows uses ACLs (Access Control Lists). An ACL is a list attached to each file or folder that names users and groups and exactly what each one is allowed to do.
- **Processes:** a process is any program running at a given moment.
- **Services:** a service is a special kind of program that runs in the background, often starting automatically at boot, with no user interface.
- **Windows event logs:** similar in purpose to the logs on Kali. The three main ones are:
  - **System:** the operating system's own events.
  - **Application:** events and crashes reported by individual programs.
  - **Security:** logins, logouts and privilege use, meaning the events worth monitoring.
- **PowerShell:** commands follow a strict verb-noun structure, such as `Get-Process`, `Get-Service` and `Get-EventLog`. The consistency is intentional.

## Wednesday: Security monitoring

**What a SIEM is.** A SIEM (Security Information and Event Management) solves the problem of logs being spread across many locations. It pulls logs from multiple sources and monitors them continuously, so a human doesn't have to watch each one by hand. It has two core jobs: bring logs together from many sources, and surface patterns across the combined data.

**How security events are collected.** Something has to forward the logs from each source machine. This is an agent or forwarder: a program installed on each server or device that watches its local logs and continuously sends them to the central SIEM.

**How detection rules work.** A detection rule is a pre-stated condition that is checked automatically every time new log data arrives. When the condition matches, an alert is fired.

**How analysts investigate alerts.**
1. Check the logs tied to the alert.
2. Check the context. Is this normal for that account? Is there a reasonable explanation, or is it a real anomaly?
3. Decide: real threat, false positive, or more information needed.

**Why logging quality matters.** What a log records determines what can be detected. If the quality is poor, correlation is hard too. Logging quality sets the ceiling of what any manual or SIEM-powered investigation can show.

## Thursday: Coding day, multi-event log analyser

I rebuilt `count_by_ip.py` so it can count **several event types at once**, using a nested dictionary (`counts[event][ip]`) and `event_types = sys.argv[1].split(",")`.

While testing I found a real bug: the script assumed the IP address is always the last field on a line (`parts[-1]`). That assumption broke on a differently shaped `REQUEST` log line, where the script picked up a path instead of an IP. This bug comes up again on Friday.

## Friday: Investigate a simulated incident

I wrote my own incident scenario, ran my analyser against it, and recorded the findings in three parts.

### What I know
A user failed to log in several times in a short period before one attempt succeeded. Later the same user tried to access other resources, and included script content in some requests, which is suspicious. My analysis tool produced a report that was not fully consistent, because some lines have a different shape.

### What I suspect
A brute-force or password-guessing attempt that later turned into an unauthorized access attempt. The repeated failures followed by an immediate success, then requests for resources the user shouldn't reach and script-like input, all fit that pattern.

### What evidence is missing or unreliable
The tool has a bug: it does not record the IP correctly for some events, because it extracts the IP by position and not by label. The `REQUEST` grouping is therefore meaningless until the logic is changed to read the value after the `ip=` label itself. Until then, the addresses for `REQUEST` events are not reliable.

## Saturday: Review and document

**Method:**
1. I built a fictional scenario: repeated failed logins, then a success, then suspicious requests.
2. I wrote the log lines myself, in a format similar to my existing logs.
3. I predicted what my multi-event analyser would output, then ran it and compared.
4. I found a real bug in the output and documented the findings as *What I know / What I suspect / What evidence is missing*.

**Limitations:**
- I wrote the log data myself, so I already knew the answer. This was not a blind investigation.
- The tool only catches the event types I tell it to look for. In a real investigation I often don't know what I'm looking for yet, so a tool like this could miss something nobody told it to search for.
- I tested on a small, clean dataset, not on noisy real-world logs.

## Sunday: Review, the evidence an attacker leaves behind

**Case study: IDOR.** An attacker can change an `id` value in a request to reach a resource that isn't theirs. That leaves a signature in the request path that defenders can investigate.

**What an analyst would see:**
- A request containing `id=1`, where `1` belongs to the admin account in my test.
- The analyst compares that id with the identity of the logged-in session (its cookie or login).
- On a vulnerable endpoint the response would normally be `200`. On a properly defended one it would be an error in the `4xx` range (such as `403` or `401`), which contradicts the success an attacker would otherwise see.

**The signature to look for:** the user id in the session and the id named in the request should be the same for any legitimate action. A mismatch between two values that are supposed to match by definition is the signature of IDOR.
