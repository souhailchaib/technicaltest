events = [
  {"id":"a1", "ts":"2026-01-30 12:00:05", "type":"email", "from":"x@a.com", "to":"info@jobexpo.ma", "subject":"Hello", "body":"Hi"},
  {"id":"a2", "ts":"2026-01-30 12:00:07", "type":"email", "from":"x@a.com", "to":"info@jobexpo.ma", "subject":"Hello", "body":"Hi"},
  {"id":"a3", "ts":"2026-01-30 12:03:10", "type":"email", "from":"x@a.com", "to":"info@jobexpo.ma", "subject":"Re: Hello", "body":"More info"},
  {"id":"b1", "ts":"2026-01-30 12:01:00", "type":"note", "author":"recruiter1", "candidate_id":"c42", "text":"Called candidate"},
  {"id":"b2", "ts":"2026-01-30 12:02:00", "type":"note", "author":"recruiter1", "candidate_id":"c42", "text":"Called candidate"}
]


from datetime import datetime

def normalize_subject(subject):
        s = subject.strip().lower()

        for prefix in ("re:", "fw:", "fwd:"):
            if s.startswith(prefix):

                s= s[len(prefix):].strip()
                s = " ".join(s.split())
        return s

def parse_ts(ts: str) -> datetime:
        return datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")

def dedupe(events):
    checked = {}

    for event in events:
        if event.get("type") == "email":

            #Tuple with content to compare with

            key = (
                "email",
                event.get("from"),
                event.get("to"),
                normalize_subject(event.get("subject")),
                event.get("body"),
            )
            #print for debugging issues
            print(key)
        elif event.get("type") == "note":
            key = (
                "note",
                event.get("author"),
                event.get("candidate_id"),
                event.get("text"),
            )
        if key not in checked:
            checked[key] = event

        else:
            # keep the earliest ts
            if parse_ts(event["ts"]) < parse_ts(checked[key]["ts"]):
                checked[key] = event

    # return deduped events 
    result = list(checked.values())
    return result

def thread_emails(events):

    threads = {}

    for e in events:
        if e.get("type") != "email":
            continue

        subject = normalize_subject(e.get("subject", ""))
        if subject not in threads:
            threads[subject] = []
        
        threads[subject].append(e)
    
    # sort each thread by ts
    for subject, emails in threads.items():
        emails.sort(key=lambda x: parse_ts(x["ts"]))

    return threads



#Process the events

dedups = dedupe(events)
threads = thread_emails(events)



# Test 1: a1 and a2 duplicates -> keep earliest (a1)

assert any(e["id"] == "a1" for e in dedups)
assert not any(e["id"] == "a2" for e in dedups)

# Test 2: b1 and b2 duplicates -> keep earliest (b1)

assert any(e["id"] == "b1" for e in dedups)
assert not any(e["id"] == "b2" for e in dedups)

# Test 3: a3 should stay
assert any(e["id"] == "a3" for e in dedups)

# Test 4: total after dedupe should be 3
assert len(dedups) == 3

# Threading test: "hello" thread exists and is ordered
assert "hello" in threads
assert [e["id"] for e in threads["hello"]] == ["a1","a2","a3"]




print("Total number of input events:", len(events))
print("Total number after deduplication:", len(dedups))
print("Number of email threads:", len(threads))
print("All tests passed!")
print("Number of email threads:", len(threads))


for subj, emails in threads.items():
    
    emails.sort(key=lambda e: e["ts"])

    first_ts = emails[0]["ts"]
    last_ts = emails[-1]["ts"]

    print("Normalized subject:", subj)
    print("Number of emails:", len(emails))
    print("First timestamp:", first_ts)
    print("Last timestamp:", last_ts)