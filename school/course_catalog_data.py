"""
APA-oriented course library for Subject (LunarLearn).
Structured like a national K-12 catalog; content and sections are owned by APA teachers.
Codes are unique keys used when seeding Course rows.
"""

CATEGORIES = [
    ("orientation", "Orientation"),
    ("math", "Math"),
    ("ela", "English Language Arts"),
    ("science", "Science"),
    ("history", "History & Social Sciences"),
    ("language", "World Language"),
    ("arts", "Visual & Performing Arts"),
    ("electives", "Electives"),
    ("programming", "Programming & Technology"),
    ("ap", "AP Courses"),
    ("credit_recovery", "Credit Recovery"),
]

# (code, title, category_key, is_elective, description)
COURSES = [
    # Orientation
    ("ORI100", "Welcome to Subject", "orientation", True, "Get oriented to virtual learning at Anderson Prep."),

    # Math core
    ("ALG1A", "Algebra I A", "math", False, "Foundations of algebra: equations, inequalities, and linear functions."),
    ("ALG1B", "Algebra I B", "math", False, "Continuation of Algebra I: systems, exponents, and quadratics."),
    ("ALG2A", "Algebra II A", "math", False, "Advanced algebra: polynomials, complex numbers, and functions."),
    ("ALG2B", "Algebra II B", "math", False, "Algebra II continued: rational expressions, sequences, and intro stats."),
    ("GEOA", "Geometry A", "math", False, "Euclidean geometry: proofs, congruence, and constructions."),
    ("GEOB", "Geometry B", "math", False, "Similarity, right triangles, circles, and volume."),
    ("PREALGA", "Algebra Foundations (Pre-Algebra) A", "math", False, "Number sense, ratios, and pre-algebra readiness."),
    ("PREALGB", "Algebra Foundations (Pre-Algebra) B", "math", False, "Integers, expressions, and linear thinking."),
    ("IM1A", "Integrated Math I A", "math", False, "Integrated pathway year 1, semester A."),
    ("IM1B", "Integrated Math I B", "math", False, "Integrated pathway year 1, semester B."),
    ("IM2A", "Integrated Math II A", "math", False, "Integrated pathway year 2, semester A."),
    ("IM2B", "Integrated Math II B", "math", False, "Integrated pathway year 2, semester B."),
    ("IM3A", "Integrated Math III A", "math", False, "Integrated pathway year 3, semester A."),
    ("IM3B", "Integrated Math III B", "math", False, "Integrated pathway year 3, semester B."),
    ("PRECALA", "Pre-Calculus A", "math", False, "Functions, trigonometry foundations, and analytic prep."),
    ("PRECALB", "Pre-Calculus B", "math", False, "Advanced functions and limits orientation."),
    ("ADVMATHA", "Advanced Math and Trigonometry A", "math", False, "Trigonometry and advanced problem solving A."),
    ("ADVMATHB", "Advanced Math and Trigonometry B", "math", False, "Trigonometry and advanced problem solving B."),

    # ELA
    ("ENG1A", "English I A", "ela", False, "Literature, composition, and academic writing foundations."),
    ("ENG1B", "English I B", "ela", False, "Continued literary analysis and writing."),
    ("ENG2A", "English II A", "ela", False, "World literature and argument writing."),
    ("ENG2B", "English II B", "ela", False, "Rhetoric, research, and extended composition."),
    ("ENG3A", "English III A", "ela", False, "American literature and critical essays."),
    ("ENG3B", "English III B", "ela", False, "American voices and research writing."),
    ("ENG4A", "English IV A", "ela", False, "Senior literature and college-ready composition."),
    ("ENG4B", "English IV B", "ela", False, "Genre study and capstone writing."),
    ("COLWRTA", "College Writing A", "ela", False, "College-level essays, sources, and voice."),
    ("COLWRTB", "College Writing B", "ela", False, "Research papers and revision workshops."),

    # Science
    ("BIOA", "Biology A", "science", False, "Cells, genetics, and the living world."),
    ("BIOB", "Biology B", "science", False, "Ecology, evolution, and human biology."),
    ("CHEMA", "Chemistry A", "science", False, "Matter, reactions, and stoichiometry foundations."),
    ("CHEMB", "Chemistry B", "science", False, "Bonding, gases, and lab reasoning."),
    ("PHYSA", "Physics A", "science", False, "Motion, forces, and energy."),
    ("PHYSB", "Physics B", "science", False, "Waves, electricity, and modern topics."),

    # History
    ("WHA", "World History A", "history", False, "Early civilizations through early modern world."),
    ("WHB", "World History B", "history", False, "Modern world history and global connections."),
    ("USHA", "United States History A", "history", False, "Founding through Reconstruction era themes."),
    ("USHB", "United States History B", "history", False, "Industrialization through contemporary US."),
    ("GOV", "United States Government & Politics", "history", False, "Constitution, institutions, and civic participation."),
    ("ECON", "Economics", "history", False, "Micro and macro basics for high school."),
    ("ETHN", "Ethnic Studies", "history", True, "Identity, community, and diverse US experiences."),
    ("PHILA", "Philosophy A", "history", True, "Ethics, logic, and big questions."),
    ("PHILB", "Philosophy B", "history", True, "Knowledge, reality, and applied philosophy."),
    ("PSYCHA", "Psychology A", "history", True, "Brain, behavior, and research methods intro."),
    ("PSYCHB", "Psychology B", "history", True, "Development, personality, and social psychology."),

    # World languages
    ("SP1A", "Spanish I A", "language", False, "Beginning Spanish: speaking, listening, culture."),
    ("SP1B", "Spanish I B", "language", False, "Spanish I continued."),
    ("SP2A", "Spanish II A", "language", False, "Intermediate Spanish structures and conversation."),
    ("SP2B", "Spanish II B", "language", False, "Spanish II continued."),
    ("FR1A", "French I A", "language", False, "Beginning French language and culture."),
    ("FR1B", "French I B", "language", False, "French I continued."),
    ("FR2A", "French II A", "language", False, "Intermediate French."),
    ("FR2B", "French II B", "language", False, "French II continued."),

    # Arts
    ("DRAW1", "Drawing I", "arts", True, "Line, form, and observational drawing."),
    ("PHOTO1", "Photography I", "arts", True, "Composition, light, and digital photography basics."),
    ("MUSPROD", "Music Production & Digital Media", "arts", True, "DAWs, beats, and creative audio projects."),
    ("ACTING", "Introduction to Acting", "arts", True, "Stage presence, scenes, and performance craft."),

    # Electives
    ("HEALTH", "Health", "electives", True, "Wellness, decision-making, and healthy habits."),
    ("PEA", "Physical Education A", "electives", True, "Fitness goals and activity planning (virtual-friendly)."),
    ("PEB", "Physical Education B", "electives", True, "Continued fitness and lifelong movement."),
    ("FINLIT1", "Financial Literacy I: Personal Finance", "electives", True, "Banking, credit, and everyday money skills."),
    ("FINLIT2", "Financial Literacy II: Budgeting and Investing", "electives", True, "Budgets, investing basics, and long-term planning."),
    ("ENGRA", "Introduction to Engineering A", "electives", True, "Design thinking and engineering process."),
    ("ENGRB", "Introduction to Engineering B", "electives", True, "Prototyping and applied engineering challenges."),
    ("SOCENT", "Social Media and Entrepreneurship", "electives", True, "Digital branding and small-venture skills."),
    ("SENSEM", "Senior Seminar", "electives", True, "Capstone planning, portfolios, and next steps after HS."),

    # Programming & Technology (extra variety)
    ("CSINTRO", "Introduction to Computer Science", "programming", True, "Algorithms, problem solving, and first programs."),
    ("PYTH1", "Python Programming I", "programming", True, "Variables, loops, functions, and small projects in Python."),
    ("PYTH2", "Python Programming II", "programming", True, "Data structures, files, and intermediate projects."),
    ("WEBDEV1", "Web Development I", "programming", True, "HTML, CSS, and accessible page building."),
    ("WEBDEV2", "Web Development II", "programming", True, "Interactive pages and introductory JavaScript."),
    ("GAMEDDEV", "Intro to Game Design", "programming", True, "Mechanics, levels, and simple game prototypes."),
    ("DATA1", "Data Literacy & Spreadsheets", "programming", True, "Tables, charts, and making sense of data."),
    ("CYBER1", "Cybersecurity Basics", "programming", True, "Passwords, privacy, phishing, and safe online habits."),
    ("AIINTRO", "Introduction to AI Literacy", "programming", True, "What AI is, how to use tools responsibly, and limits."),

    # AP (titles only; teachers supply curriculum alignment)
    ("APSTATA", "AP Statistics A", "ap", False, "AP Statistics semester A (teacher-aligned)."),
    ("APSTATB", "AP Statistics B", "ap", False, "AP Statistics semester B."),
    ("APENGLA", "AP English Language and Composition A", "ap", False, "AP Lang semester A."),
    ("APENGLB", "AP English Language and Composition B", "ap", False, "AP Lang semester B."),
    ("APGOV", "AP United States Government and Politics", "ap", False, "AP Government."),
    ("APARTHA", "AP Art History A", "ap", False, "AP Art History semester A."),
    ("APARTHB", "AP Art History B", "ap", False, "AP Art History semester B."),
    ("APCSP", "AP Computer Science Principles", "ap", False, "AP CSP: computing ideas and projects."),
    ("APCS_A", "AP Computer Science A", "ap", False, "AP CSA: Java-oriented programming pathway."),

    # Credit recovery samples
    ("ALG1A-CR", "Algebra I Credit Recovery A", "credit_recovery", False, "Credit recovery pathway for Algebra I A."),
    ("ALG1B-CR", "Algebra I Credit Recovery B", "credit_recovery", False, "Credit recovery pathway for Algebra I B."),
    ("ENG1A-CR", "English I Credit Recovery A", "credit_recovery", False, "Credit recovery pathway for English I A."),
    ("ENG1B-CR", "English I Credit Recovery B", "credit_recovery", False, "Credit recovery pathway for English I B."),
    ("BIOA-CR", "Biology Credit Recovery A", "credit_recovery", False, "Credit recovery pathway for Biology A."),
    ("BIOB-CR", "Biology Credit Recovery B", "credit_recovery", False, "Credit recovery pathway for Biology B."),
    ("USHA-CR", "United States History Credit Recovery A", "credit_recovery", False, "Credit recovery pathway for US History A."),
    ("USHB-CR", "United States History Credit Recovery B", "credit_recovery", False, "Credit recovery pathway for US History B."),
]


def courses_by_category():
    buckets = {key: [] for key, _ in CATEGORIES}
    labels = dict(CATEGORIES)
    for code, title, cat, elective, desc in COURSES:
        buckets.setdefault(cat, []).append({
            "code": code,
            "title": title,
            "category": cat,
            "category_label": labels.get(cat, cat),
            "is_elective": elective,
            "description": desc,
        })
    return [(key, label, buckets.get(key, [])) for key, label in CATEGORIES]
