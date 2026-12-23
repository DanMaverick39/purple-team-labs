# Week 7: OWASP Juice Shop, DOM XSS Lifecycle

**Author:** Dan | **Environment:** Kali Linux VM, OWASP Juice Shop (installed with `sudo apt install juice-shop`), reachable only from my own machine at `127.0.0.1:42000`

This week I took one vulnerability, DOM-based XSS, through its full lifecycle: understand it, reproduce it, look for evidence, write a detection hypothesis, propose a fix, retest, and document the result.

---

## Monday: Lab setup and scope

- **Lab environment:** my own Kali VM, with Juice Shop at `127.0.0.1:42000` (confirmed), reachable only from my own machine.
- **App under test:** OWASP Juice Shop.
- **Boundaries:** only this application, only on my own machine. There is no real-world target.
- **Vulnerability studied:** XSS.
- **Evidence I expected to collect:**
  - request logs showing how a script was submitted as input;
  - a server response that either displays the input as it is or safely encodes it;
  - if the payload is stored, the same record re-triggering on every page reload.

## Tuesday: Understand the vulnerability

**Did my first payload trigger Juice Shop's "challenge solved" check?** No. The Score Board did not change either. I had typed the payload with quotes, while the challenge checks for an exact string that uses backticks. The exploit itself still ran; only the game's string match failed.

**Why is this DOM XSS?** The page's own JavaScript reads a value and writes it into the page unsafely. The `#` in a URL marks the fragment, which the browser keeps to itself and never sends to the server. I also saw no new request leave the browser (DevTools Network tab), which confirms the attack is DOM-based and not reflected.

## Wednesday: Investigate the evidence

**Prediction:** I would find no trace of my search in the logs, because no request reached the server. Only the page's JavaScript did anything.

**Output** (`journalctl -u juice-shop`):

```
Dec 09 06:35:44 kali npm[89617]: info: Solved 1-star localXssChallenge (DOM XSS)
Dec 09 06:35:44 kali npm[89617]: info: Cheat score for tutorial localXssChallenge solved in 3min (expected ~1min) with hints allowed: 0
Dec 09 06:37:57 kali npm[89617]: info: Solved 1-star xssBonusChallenge (Bonus Payload)
Dec 09 06:37:57 kali npm[89617]: info: Cheat score for tutorial xssBonusChallenge solved in 2min (expected ~1min) with hints allowed: 0
```

**Conclusion:** Juice Shop's server logs recorded nothing about the attack. The exploit left no server-side trace. The only related lines are the game's own scoring telemetry, which is not evidence of the exploit.

## Thursday: Develop a detection hypothesis

Pages read URL fragments all the time for harmless reasons, so "the page reads the URL" is not a useful trigger on its own. The part that matters is what happens to the value next.

**Hypothesis (first version):** If client-side JavaScript reads a value from the URL fragment and inserts it directly into the page's DOM without sanitization, log the event with the value, the source, and the target element.

*Refined in Week 8 (see the Week 8 purple-team report): I added a content test and logged the decoded value, to reduce false positives.*

## Friday: Improve the defensive controls

**Cause:** the page takes the fragment value and puts it into the page as raw HTML, with something like `element.innerHTML = fragmentValue`, so the browser builds real elements from attacker-controlled text.

**Fix:** replace `.innerHTML` with `.textContent`, which inserts the value as plain text that the browser never parses as HTML. If HTML must genuinely be inserted, sanitize it first with a library such as DOMPurify, which strips harmful tags before insertion.

This closes the gap because the value is no longer interpreted as markup, so a payload is displayed as harmless text.

## Saturday: Retest

I could not patch Juice Shop's own source, so I retested by reasoning through the mechanism. *(In Week 8 I tested the same fix for real on a local stand-in page.)*

- **With `.textContent`:** my typed payload would be shown as plain text. No element is created and nothing executes, so there would be no alert. My detection rule fires only when unfiltered input is written into the DOM, so it would stay quiet as well.
- **Would the detection hypothesis have caught the original exploit?** Yes. The unpatched page does exactly what the hypothesis describes: it reads the fragment and inserts it into the DOM without sanitization.

## Sunday: Document the findings

**What worked:** the DOM XSS was reproduced successfully. A fix was identified (`.innerHTML` replaced with `.textContent`) to stop the client-side JavaScript from writing the fragment into the DOM as unfiltered HTML.

**What did not work:** Juice Shop's built-in "challenge solved" detection did not register my first attempt, because I used quotes where it expected backticks.

**What remains uncertain:** I could not implement the fix in Juice Shop itself, so I could not confirm there that it works. The mechanism was only reasoned through at this point.
