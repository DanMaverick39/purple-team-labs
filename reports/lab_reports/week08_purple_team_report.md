# Purple-Team Report: DOM XSS in OWASP Juice Shop

**Author:** Dan | **Date:** 18 Dec 2026

---

## 1. Executive summary

- **What I found:** a DOM-based XSS vulnerability. The page takes a value from the URL fragment and writes it into the page's DOM without filtering it.
- **How serious:** it is a real vulnerability. An attacker could inject a script that steals a victim's session.
- **Could I detect it?** Not from the logs, because the whole attack happens in the browser. I wrote a client-side detection rule and tested it on five self-written events. It caught the payload, but missed an uppercase `<IMG>` tag on the first run. I fixed that by making the match case-insensitive.
- **Did the fix work?** Yes, on a stand-in test page. Replacing `innerHTML` with `textContent` made the payload display as inert text instead of running.
- **Limits:** I could not patch Juice Shop itself, my test events were written (and predicted) by me, and the rule checks only four patterns. Wider testing is still needed.

## 2. Scope

- **Target:** OWASP Juice Shop, running on my own Kali VM at port 42000, reachable only from my own machine.
- **Tested:** a payload entered in the search bar.
- **Not tested:** other attacks such as SQL injection, or other forms of XSS.
- **Why this was permitted:** Juice Shop is built for people to practise vulnerability testing safely, and it was running on my own machine.

## 3. Methodology

1. I entered the payload in the search bar. It executed successfully.
2. I checked the logs for any record of it and found none, which showed the attack happened only on the client side.
3. I wrote a detection rule so that this kind of activity would be logged by the client-side JavaScript: if unfiltered text containing harmful executable content is written into the page's DOM, the event should raise an alert and be logged.
4. I tested the rule on five self-written events.
5. I could not apply the fix to Juice Shop itself, so I tested it on a stand-in page with the same behaviour. I replaced `.innerHTML` with `.textContent`, so the input is inserted as plain text.
6. I retested, and the page displayed exactly what I typed.

## 4. Finding

The vulnerability is DOM-based XSS. The payload was:

`<iframe src="javascript:alert('xss')">`

It is DOM-based because the payload is written into the DOM by the page's own client-side JavaScript. There is no communication with the server.

## 5. Evidence

- **Payload string:** `<iframe src="javascript:alert('xss')">`
- **Network tab:** zero new server requests.
- **`journalctl` result:** no log of any request being sent to the server.

## 6. Impact

An attacker could craft a link whose fragment contains a payload. When a victim opens it, the payload is written into the page and runs in the victim's browser. From there the attacker could read the victim's session and impersonate them.

## 7. Detection results

**Final rule:** if client-side JavaScript reads a value from the URL fragment and inserts it into the DOM without sanitization, and the decoded value contains a `<` followed by a flagged tag name or the string `javascript:` (matched case-insensitively), log the event with the decoded value, the source and the target element.

**The four flagged patterns:** `<script`, `<iframe`, `<img`, `javascript:`

**Test events:**

| Event | Expected | First run (case-sensitive) | Final run (`.lower()`) |
|---|---|---|---|
| `#section2`, sanitized=no | QUIET | QUIET | QUIET |
| iframe payload, sanitized=no | FIRE | FIRE | FIRE |
| `#price<100`, sanitized=no | QUIET | QUIET | QUIET |
| iframe payload, sanitized=yes | QUIET | QUIET | QUIET |
| `<IMG src=x onerror=...>`, sanitized=no | FIRE | **QUIET (missed)** | FIRE |

The first run was case-sensitive, so the uppercase `<IMG` did not match the lowercase `<img` pattern, and the attack went undetected. Lowercasing the value before searching it fixed this. (Script: `scripts/python/should_fire.py`.)

## 8. Remediation

Replace `element.innerHTML = fragmentValue` with `element.textContent = fragmentValue`, so the value is inserted as plain text and never parsed as HTML. If a page genuinely needs to insert HTML, sanitize it with DOMPurify first.

## 9. Retest results

**Result: PASS.** I tested both versions side by side on a local page (`labs/remediation_test.html`):

- The **`innerHTML` div** contained a real `<img onerror>` element with an event handler. This is the FAIL case, and the payload ran.
- The **`textContent` div** held the same payload as inert text, with no child element. This is the PASS case, because the browser never parsed it as a tag.

Note: `location.hash` returns the percent-encoded form, so `decodeURIComponent()` was needed before writing the value.

![Retest page in DevTools: the innerHTML div contains a real img element, the textContent div holds inert text](screenshots/Screenshot_2026-12-17_10_09_26.png)

## 10. Limitations

- The fix was tested on a stand-in page, so I could not prove it works in Juice Shop itself.
- The test events were written by me and the outcomes were predicted in advance, so this was not a blind test.
- The rule checks only four patterns, which is a small slice of the possible attacks in the real world. Tags such as `<svg` or `<body` would slip past it.
- The tests cover the rule's logic only. I did not test real browser traffic.
