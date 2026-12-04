# Grading, auto-grader, and Skyward

## How Subject grades work (now)

1. Teacher creates an **Assignment** (optionally with a **Rubric**).
2. Student submits work → `Submission`.
3. Teacher enters **official** `grade` + `feedback` (or confirms a **draft**).
4. Student sees official scores under **My Scores** / gradebook.

**Draft grades** (`draft_grade`, `draft_feedback`) are suggestions only. They never replace the official grade until a teacher accepts them.

## Auto-grader (planned phases)

| Phase | What |
|-------|------|
| 1 (now) | Rubric text + criteria stored on the assignment; rule-based draft possible (keyword / completeness checks) |
| 2 | Teacher clicks “Suggest draft score” using rubric criteria |
| 3 | Optional AI model scores against rubric → still writes **draft only** |
| 4 | Teacher reviews, edits, publishes official grade |

AI must not silently change student records. APA students are minors; teachers stay in the loop.

## Skyward / SIS sync (later)

Skyward is a **district system**. Typical constraints:

- No unofficial “scrape Skyward and push grades” from a student-built app.
- Real integrations use **district IT**, approved APIs, or export files (CSV) on a schedule.
- One low assignment should not blindly overwrite a course grade in Skyward.

**Safer design for Subject:**

1. Subject is the **working gradebook** for the virtual class.
2. Teacher (or admin) sets a **sync schedule** (e.g. Friday 4pm) or clicks **Export for Skyward**.
3. Export is a **summary** the teacher reviews: course averages or assignment scores as the school defines.
4. District imports into Skyward (or a future official connector).

We will **not** auto-push live grade changes into Skyward without explicit teacher/admin action and a real integration path.

## Teacher controls to build next

- Rubric editor on assignment create
- “Accept draft → official grade” button
- Gradebook grid per section
- Optional “export CSV” for SIS
