"""
Premade semester outlines by subject area.
Teachers still run sections (roster, Meet, grading); the platform ships the path.
16 lesson slots ≈ one high-school semester of weekly modules.
"""

# category_key from course_catalog_data → list of (lesson_title, reading_blurb)
# Blurbs are short study guides; video is auto-suggested at seed time.

MATH = [
    ("Week 1: Foundations and number sense", "Review number operations, absolute value, and order of operations. Practice translating words into expressions."),
    ("Week 2: Expressions and properties", "Simplify expressions. Use commutative, associative, and distributive properties."),
    ("Week 3: Solving one-step equations", "Solve one-step equations with addition, subtraction, multiplication, and division. Check solutions."),
    ("Week 4: Multi-step equations", "Combine like terms and use inverse operations to solve multi-step equations."),
    ("Week 5: Inequalities", "Graph and solve one-variable inequalities. Understand open and closed endpoints."),
    ("Week 6: Introduction to functions", "Define relations vs functions. Use function notation and tables."),
    ("Week 7: Linear functions and slope", "Find slope from graphs and points. Interpret rate of change."),
    ("Week 8: Writing linear equations", "Write equations in slope-intercept and point-slope form from real situations."),
    ("Week 9: Graphing linear equations", "Graph lines from equations. Identify intercepts and slope from a graph."),
    ("Week 10: Systems of equations", "Solve systems by graphing and substitution. Interpret intersection points."),
    ("Week 11: Systems application", "Solve systems with elimination. Word problems with two unknowns."),
    ("Week 12: Exponents basics", "Product, quotient, and power rules for exponents with positive integers."),
    ("Week 13: Polynomials", "Add, subtract, and multiply polynomials. Identify degree and leading coefficient."),
    ("Week 14: Factoring overview", "Greatest common factor and simple trinomial factoring."),
    ("Week 15: Quadratic introduction", "Explore parabolas and the standard form of a quadratic."),
    ("Week 16: Semester review and reflection", "Review key skills from the semester. Reflect on problem-solving strategies."),
]

ELA = [
    ("Week 1: Active reading strategies", "Annotate for claim, evidence, and questions. Practice summarizing without copying."),
    ("Week 2: Narrative structure", "Plot, conflict, and character motivation in short texts."),
    ("Week 3: Voice and style", "Diction, tone, and how word choice changes meaning."),
    ("Week 4: Paragraph construction", "Topic sentence, support, and concluding sentence. Transitions."),
    ("Week 5: Thesis statements", "Write clear, arguable thesis statements for short essays."),
    ("Week 6: Using evidence", "Quote, paraphrase, and explain evidence. Avoid dropped quotes."),
    ("Week 7: Informational texts", "Main idea, supporting details, and text features."),
    ("Week 8: Comparing texts", "Compare themes or arguments across two short works."),
    ("Week 9: Rhetoric basics", "Ethos, pathos, logos in everyday and academic examples."),
    ("Week 10: Research skills", "Search, evaluate sources, and take organized notes."),
    ("Week 11: Citation and academic honesty", "Why citation matters. Simple in-text citation practice."),
    ("Week 12: Poetry and figurative language", "Metaphor, imagery, and sound devices with close reading."),
    ("Week 13: Drama and dialogue", "How dialogue reveals character and advances conflict."),
    ("Week 14: Revision workshop", "Revise for clarity, organization, and stronger verbs."),
    ("Week 15: Presentation skills", "Plan a short oral or video presentation of an idea."),
    ("Week 16: Portfolio reflection", "Select best work and write a short reflection on growth."),
]

SCIENCE = [
    ("Week 1: Science practices", "Ask questions, define variables, and plan fair tests."),
    ("Week 2: Measurement and data", "Units, precision, and organizing data in tables."),
    ("Week 3: Graphing scientific data", "Choose graph types and describe trends."),
    ("Week 4: Matter and models", "Particles, states of matter, and simple models."),
    ("Week 5: Energy overview", "Forms of energy and conservation ideas."),
    ("Week 6: Cells or core structure topic", "Structure and function at a foundational level for this course."),
    ("Week 7: Systems in nature", "Inputs, outputs, and feedback in a system."),
    ("Week 8: Cause and effect", "Distinguish correlation from mechanistic explanation."),
    ("Week 9: Lab reasoning", "Claims, evidence, and reasoning (CER) written practice."),
    ("Week 10: Key process deep dive", "Focus on a central process for this science course (e.g., reaction, cycle, or force)."),
    ("Week 11: Quantitative reasoning", "Use formulas or ratios appropriate to the course."),
    ("Week 12: Real-world applications", "Connect course ideas to technology, health, or environment."),
    ("Week 13: Misconceptions checkup", "Identify common wrong models and correct them with evidence."),
    ("Week 14: Project planning", "Plan a short investigation or explanation project."),
    ("Week 15: Project presentation", "Share findings with clear visuals and vocabulary."),
    ("Week 16: Semester synthesis", "Concept map the big ideas of the semester."),
]

HISTORY = [
    ("Week 1: Historical thinking", "Source, context, and corroboration. What counts as evidence?"),
    ("Week 2: Timeline and causation", "Sequence events and distinguish causes from effects."),
    ("Week 3: Geography and place", "How location and resources shape societies."),
    ("Week 4: Political structures", "Compare forms of government or leadership in the unit era."),
    ("Week 5: Economic life", "Trade, labor, and resources in historical context."),
    ("Week 6: Social structures", "Class, status, and daily life for different groups."),
    ("Week 7: Culture and belief", "Religion, art, or ideology as historical forces."),
    ("Week 8: Conflict and cooperation", "Wars, alliances, and negotiations."),
    ("Week 9: Primary source workshop", "Close-read a short primary source and cite details."),
    ("Week 10: Turning points", "Identify a turning point and argue why it mattered."),
    ("Week 11: Multiple perspectives", "Compare two viewpoints on the same event."),
    ("Week 12: Continuity and change", "What stayed the same? What changed over the period?"),
    ("Week 13: Civic connections", "Link historical ideas to modern civic life."),
    ("Week 14: Research mini-project", "Investigate a focused question with at least two sources."),
    ("Week 15: Argument essay", "Write a short evidence-based historical argument."),
    ("Week 16: Reflection and review", "Review themes and reflect on skills gained."),
]

LANGUAGE = [
    ("Week 1: Sounds and greetings", "Alphabet/sounds, hello/goodbye, polite phrases."),
    ("Week 2: Introductions", "Name, age, origin, and simple questions."),
    ("Week 3: Numbers and time", "Counting, dates, and telling time basics."),
    ("Week 4: Family and descriptions", "Family vocabulary and common adjectives."),
    ("Week 5: School and daily routine", "Classes, schedules, and everyday verbs."),
    ("Week 6: Food and preferences", "Foods, likes/dislikes, and ordering phrases."),
    ("Week 7: Present tense practice", "High-frequency present tense patterns."),
    ("Week 8: Listening lab", "Listen for gist and key details in short clips."),
    ("Week 9: Speaking practice", "Record or rehearse a short guided conversation."),
    ("Week 10: Home and city", "Places around town and simple directions."),
    ("Week 11: Past experiences intro", "Introduce past-time storytelling at a novice level."),
    ("Week 12: Culture spotlight", "Explore a cultural tradition or celebration."),
    ("Week 13: Reading short texts", "Cognates, context clues, and comprehension questions."),
    ("Week 14: Writing workshop", "Write a short paragraph with a checklist of target structures."),
    ("Week 15: Integrated performance", "Combine listening, speaking, and writing on one theme."),
    ("Week 16: Portfolio and reflection", "Collect best samples and set goals for next term."),
]

ARTS = [
    ("Week 1: Creative habits", "Observation, sketching/journaling, and giving feedback."),
    ("Week 2: Elements of the craft", "Core elements for this art form (line, shot, rhythm, etc.)."),
    ("Week 3: Tools and setup", "Safe, effective use of basic tools or software."),
    ("Week 4: Technique drill A", "Focused practice on a foundational technique."),
    ("Week 5: Technique drill B", "Build on last week with a slightly harder drill."),
    ("Week 6: Study of exemplars", "Analyze a professional or historical example."),
    ("Week 7: Mini project 1", "Complete a small project with a clear constraint."),
    ("Week 8: Critique practice", "Describe, analyze, and suggest improvements kindly."),
    ("Week 9: Technique drill C", "New technique that unlocks more complex work."),
    ("Week 10: Iteration", "Revise mini project 1 using critique notes."),
    ("Week 11: Mini project 2", "A second project with audience or purpose in mind."),
    ("Week 12: Collaboration or theme", "Work with a theme, prompt, or partner constraint."),
    ("Week 13: Documentation", "Photograph, record, or write about your process."),
    ("Week 14: Portfolio selection", "Choose works and write artist notes."),
    ("Week 15: Showcase prep", "Prepare a short presentation of your work."),
    ("Week 16: Reflection", "What improved? What will you practice next?"),
]

ELECTIVES = [
    ("Week 1: Course goals and habits", "Set goals and learn how this elective is assessed."),
    ("Week 2: Core vocabulary", "Learn essential terms used throughout the course."),
    ("Week 3: Skill foundation A", "Practice the first major skill of the elective."),
    ("Week 4: Skill foundation B", "Practice the second major skill."),
    ("Week 5: Case study", "Study a real example related to the elective."),
    ("Week 6: Tools and resources", "Learn the main tools (apps, frameworks, or methods)."),
    ("Week 7: Guided practice", "Complete a structured practice task with checkpoints."),
    ("Week 8: Checkpoint quiz and review", "Check understanding and repair gaps."),
    ("Week 9: Applied project kickoff", "Define a project goal and success criteria."),
    ("Week 10: Project build week", "Produce a draft of the main project."),
    ("Week 11: Feedback and revise", "Use feedback to improve the draft."),
    ("Week 12: Ethics and responsibility", "Discuss responsible use of skills in this field."),
    ("Week 13: Advanced technique", "Try one intermediate technique beyond the basics."),
    ("Week 14: Showcase", "Present or submit the polished project."),
    ("Week 15: Career and pathways", "Explore related careers or further learning."),
    ("Week 16: Reflection and goals", "Reflect and plan next steps."),
]

PROGRAMMING = [
    ("Week 1: What programs are", "Inputs, outputs, and step-by-step thinking. Install or open your coding environment."),
    ("Week 2: Variables and types", "Store values, name things clearly, and print output."),
    ("Week 3: Decisions", "If/else logic and boolean conditions."),
    ("Week 4: Loops", "Repeat work with for/while patterns and avoid infinite loops."),
    ("Week 5: Functions", "Write reusable functions with parameters and return values."),
    ("Week 6: Debugging", "Read error messages and use print-based debugging."),
    ("Week 7: Collections", "Lists/arrays (or equivalent) and common operations."),
    ("Week 8: Mini project: utility script", "Build a small useful program from a brief."),
    ("Week 9: File or data basics", "Read simple data or structured input."),
    ("Week 10: Modular design", "Split code into functions/modules with clear responsibilities."),
    ("Week 11: Testing your code", "Manual test cases and edge cases."),
    ("Week 12: Web or UI intro", "If web track: HTML structure; else simple interface ideas."),
    ("Week 13: APIs or libraries overview", "Use a library or simple API concept appropriately."),
    ("Week 14: Capstone build", "Implement a larger project with a short specification."),
    ("Week 15: Code review and polish", "Refactor names, remove duplication, and comment why."),
    ("Week 16: Demo and reflection", "Demo your project and write a short postmortem."),
]

AP = [
    ("Week 1: Course framework and exam skills", "Understand units, weighting, and free-response habits."),
    ("Week 2: Foundational concept 1", "Core idea 1 from the AP outline with practice items."),
    ("Week 3: Foundational concept 2", "Core idea 2 with short free-response practice."),
    ("Week 4: Foundational concept 3", "Core idea 3 with multiple-choice practice."),
    ("Week 5: Data and evidence", "Work with data, documents, or code traces as required."),
    ("Week 6: Writing like the exam", "Timed short responses with a rubric checklist."),
    ("Week 7: Mid-unit synthesis", "Connect several topics in one practice set."),
    ("Week 8: Practice performance task / FRQ set", "Simulate a chunk of exam-style work."),
    ("Week 9: Deeper topic A", "Advance into a heavier unit topic."),
    ("Week 10: Deeper topic B", "Continue advanced topic with mixed practice."),
    ("Week 11: Deeper topic C", "Application and analysis items."),
    ("Week 12: Mixed practice", "Spiral review of earlier units."),
    ("Week 13: Full practice section", "Timed section practice and error log."),
    ("Week 14: Weak-area clinic", "Target the three weakest skills from your error log."),
    ("Week 15: Strategy and timing", "Pacing plans and question triage."),
    ("Week 16: Final review", "High-yield review sheet and reflection."),
]

CREDIT_RECOVERY = [
    ("Module 1: Diagnostic and goals", "Identify gaps and set a recovery plan."),
    ("Module 2: Essential skill block A", "Relearn the first essential skill with practice."),
    ("Module 3: Essential skill block B", "Relearn the second essential skill with practice."),
    ("Module 4: Essential skill block C", "Relearn the third essential skill with practice."),
    ("Module 5: Guided practice set", "Mixed practice with immediate feedback opportunities."),
    ("Module 6: Application", "Apply skills to a short real scenario or word problems."),
    ("Module 7: Checkpoint assessment", "Demonstrate mastery on a focused checkpoint."),
    ("Module 8: Repair week", "Revisit missed checkpoint items until correct."),
    ("Module 9: Essential skill block D", "Next required skill cluster."),
    ("Module 10: Essential skill block E", "Continue required skill cluster."),
    ("Module 11: Cumulative practice", "Spiral earlier modules."),
    ("Module 12: Project or writing sample", "Produce one authentic artifact for the credit."),
    ("Module 13: Review for credit test", "Organized review using a checklist of standards."),
    ("Module 14: Practice credit test", "Simulate the final demonstration of mastery."),
    ("Module 15: Final fixes", "Teacher-directed repair of remaining gaps."),
    ("Module 16: Credit demonstration", "Final assessment and reflection on growth."),
]

ORIENTATION = [
    ("Welcome and platform tour", "Learn how lessons, Meet, assignments, and messages work."),
    ("Time management for virtual school", "Build a weekly schedule and a distraction plan."),
    ("Academic honesty", "Original work, citation, and acceptable help."),
    ("Communication skills", "How to email teachers and ask clear questions."),
    ("Reading and note systems", "A simple system for notes and review."),
    ("Goal setting", "Set semester goals and track them."),
    ("Wellness and balance", "Sleep, breaks, and asking for help early."),
    ("Mid-course check-in", "Reflect on what is working and adjust."),
]

CATEGORY_OUTLINES = {
    "math": MATH,
    "ela": ELA,
    "science": SCIENCE,
    "history": HISTORY,
    "language": LANGUAGE,
    "arts": ARTS,
    "electives": ELECTIVES,
    "programming": PROGRAMMING,
    "ap": AP,
    "credit_recovery": CREDIT_RECOVERY,
    "orientation": ORIENTATION,
}


def outline_for_course(code: str, title: str, category: str):
    """Return list of (title, content) customized with course name."""
    base = CATEGORY_OUTLINES.get(category) or ELECTIVES
    out = []
    for i, (ltitle, blurb) in enumerate(base, start=1):
        content = (
            f"Course: {title} ({code})\n\n"
            f"{blurb}\n\n"
            f"What to do:\n"
            f"1. Read this guide carefully.\n"
            f"2. Watch the lesson video.\n"
            f"3. Complete the pre-quiz (if available).\n"
            f"4. Complete any assignment your section teacher posts.\n"
        )
        out.append((ltitle, content))
    return out
