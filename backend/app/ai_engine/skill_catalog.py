from typing import Dict, List, TypedDict


class ResourceEntry(TypedDict):
    title: str
    provider: str
    url: str
    type: str


class SkillEntry(TypedDict):
    name: str
    category: str
    skill_type: str  # "technical" | "soft"
    aliases: List[str]
    related: List[str]
    resources: List[ResourceEntry]


SKILL_CATALOG: List[SkillEntry] = [
    # Languages
    {
        "name": "Python",
        "category": "Languages",
        "skill_type": "technical",
        "aliases": ["python3", "py"],
        "related": ["FastAPI", "Django", "Flask", "Pandas", "Machine Learning"],
        "resources": [
            {"title": "Official Python Tutorial", "provider": "Python.org", "url": "https://docs.python.org/3/tutorial/", "type": "Documentation"},
            {"title": "Python for Everybody", "provider": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/", "type": "Course"},
        ],
    },
    {
        "name": "TypeScript",
        "category": "Languages",
        "skill_type": "technical",
        "aliases": ["ts"],
        "related": ["JavaScript", "React", "Next.js", "Node.js"],
        "resources": [
            {"title": "TypeScript Handbook", "provider": "TypeScript", "url": "https://www.typescriptlang.org/docs/handbook/intro.html", "type": "Documentation"},
        ],
    },
    {
        "name": "JavaScript",
        "category": "Languages",
        "skill_type": "technical",
        "aliases": ["js", "ecmascript", "es6"],
        "related": ["TypeScript", "React", "Node.js", "HTML/CSS"],
        "resources": [
            {"title": "JavaScript Guide", "provider": "MDN Web Docs", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "type": "Documentation"},
        ],
    },
    {
        "name": "Java",
        "category": "Languages",
        "skill_type": "technical",
        "aliases": ["jdk", "jvm"],
        "related": ["Spring Boot", "OOP", "Data Structures & Algorithms", "SQL"],
        "resources": [
            {"title": "Dev.java Learning Path", "provider": "Oracle", "url": "https://dev.java/learn/", "type": "Guide"},
        ],
    },
    {
        "name": "C++",
        "category": "Languages",
        "skill_type": "technical",
        "aliases": ["cpp", "c plus plus"],
        "related": ["C", "Data Structures & Algorithms", "System Design"],
        "resources": [
            {"title": "Learn C++", "provider": "learncpp.com", "url": "https://www.learncpp.com/", "type": "Tutorial"},
        ],
    },
    {
        "name": "Go",
        "category": "Languages",
        "skill_type": "technical",
        "aliases": ["golang"],
        "related": ["Docker", "Kubernetes", "REST APIs", "Microservices"],
        "resources": [
            {"title": "A Tour of Go", "provider": "go.dev", "url": "https://go.dev/tour/welcome/1", "type": "Interactive"},
        ],
    },
    {
        "name": "SQL",
        "category": "Databases",
        "skill_type": "technical",
        "aliases": ["t-sql", "pl/sql", "structured query language"],
        "related": ["PostgreSQL", "MySQL", "Database Design"],
        "resources": [
            {"title": "SQLBolt Interactive Lessons", "provider": "SQLBolt", "url": "https://sqlbolt.com/", "type": "Interactive"},
        ],
    },
    # Frontend
    {
        "name": "React",
        "category": "Frontend",
        "skill_type": "technical",
        "aliases": ["reactjs", "react.js"],
        "related": ["Next.js", "TypeScript", "JavaScript", "Tailwind CSS"],
        "resources": [
            {"title": "React Official Docs", "provider": "react.dev", "url": "https://react.dev/learn", "type": "Documentation"},
        ],
    },
    {
        "name": "Next.js",
        "category": "Frontend",
        "skill_type": "technical",
        "aliases": ["nextjs"],
        "related": ["React", "TypeScript", "Tailwind CSS", "REST APIs"],
        "resources": [
            {"title": "Next.js App Router Foundations", "provider": "Vercel", "url": "https://nextjs.org/learn", "type": "Course"},
        ],
    },
    {
        "name": "Tailwind CSS",
        "category": "Frontend",
        "skill_type": "technical",
        "aliases": ["tailwindcss", "tailwind"],
        "related": ["HTML/CSS", "React", "Next.js"],
        "resources": [
            {"title": "Tailwind CSS Documentation", "provider": "Tailwind Labs", "url": "https://tailwindcss.com/docs", "type": "Documentation"},
        ],
    },
    {
        "name": "HTML/CSS",
        "category": "Frontend",
        "skill_type": "technical",
        "aliases": ["html", "html5", "css", "css3", "sass", "scss"],
        "related": ["JavaScript", "Tailwind CSS", "React"],
        "resources": [
            {"title": "Learn HTML & CSS", "provider": "web.dev", "url": "https://web.dev/learn", "type": "Course"},
        ],
    },
    # Backend & APIs
    {
        "name": "FastAPI",
        "category": "Backend & APIs",
        "skill_type": "technical",
        "aliases": ["fast api"],
        "related": ["Python", "REST APIs", "Pydantic", "Docker"],
        "resources": [
            {"title": "FastAPI User Guide", "provider": "Tiangolo", "url": "https://fastapi.tiangolo.com/tutorial/", "type": "Documentation"},
        ],
    },
    {
        "name": "Node.js",
        "category": "Backend & APIs",
        "skill_type": "technical",
        "aliases": ["nodejs", "node"],
        "related": ["Express.js", "JavaScript", "TypeScript", "REST APIs"],
        "resources": [
            {"title": "Node.js Learn", "provider": "OpenJS", "url": "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs", "type": "Documentation"},
        ],
    },
    {
        "name": "Express.js",
        "category": "Backend & APIs",
        "skill_type": "technical",
        "aliases": ["express", "expressjs"],
        "related": ["Node.js", "REST APIs", "MongoDB"],
        "resources": [
            {"title": "Express Routing & Middleware", "provider": "Express", "url": "https://expressjs.com/en/guide/routing.html", "type": "Documentation"},
        ],
    },
    {
        "name": "Django",
        "category": "Backend & APIs",
        "skill_type": "technical",
        "aliases": ["django rest framework", "drf"],
        "related": ["Python", "PostgreSQL", "REST APIs"],
        "resources": [
            {"title": "Django Official Tutorial", "provider": "Django", "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/", "type": "Documentation"},
        ],
    },
    {
        "name": "Spring Boot",
        "category": "Backend & APIs",
        "skill_type": "technical",
        "aliases": ["spring", "springboot"],
        "related": ["Java", "REST APIs", "Microservices", "PostgreSQL"],
        "resources": [
            {"title": "Spring Boot Guides", "provider": "Spring", "url": "https://spring.io/guides", "type": "Guide"},
        ],
    },
    {
        "name": "REST APIs",
        "category": "Backend & APIs",
        "skill_type": "technical",
        "aliases": ["rest", "restful", "rest api", "openapi", "swagger"],
        "related": ["FastAPI", "Express.js", "JWT Authentication", "GraphQL"],
        "resources": [
            {"title": "RESTful API Design Best Practices", "provider": "roadmap.sh", "url": "https://roadmap.sh/api-design", "type": "Roadmap"},
        ],
    },
    {
        "name": "GraphQL",
        "category": "Backend & APIs",
        "skill_type": "technical",
        "aliases": ["apollo"],
        "related": ["REST APIs", "Node.js", "TypeScript"],
        "resources": [
            {"title": "Introduction to GraphQL", "provider": "graphql.org", "url": "https://graphql.org/learn/", "type": "Documentation"},
        ],
    },
    {
        "name": "JWT Authentication",
        "category": "Backend & APIs",
        "skill_type": "technical",
        "aliases": ["jwt", "oauth", "oauth2", "authentication", "rbac"],
        "related": ["REST APIs", "FastAPI", "Cybersecurity"],
        "resources": [
            {"title": "JWT Introduction", "provider": "jwt.io", "url": "https://jwt.io/introduction", "type": "Guide"},
        ],
    },
    {
        "name": "Microservices",
        "category": "Backend & APIs",
        "skill_type": "technical",
        "aliases": ["microservice", "distributed systems"],
        "related": ["Docker", "Kubernetes", "System Design", "Kafka"],
        "resources": [
            {"title": "Microservices Pattern Guide", "provider": "microservices.io", "url": "https://microservices.io/patterns/index.html", "type": "Guide"},
        ],
    },
    # Databases
    {
        "name": "MongoDB",
        "category": "Databases",
        "skill_type": "technical",
        "aliases": ["mongo", "mongodb atlas", "pymongo", "mongoose"],
        "related": ["NoSQL", "Node.js", "FastAPI", "Database Design"],
        "resources": [
            {"title": "MongoDB University Free Courses", "provider": "MongoDB", "url": "https://learn.mongodb.com/", "type": "Course"},
        ],
    },
    {
        "name": "PostgreSQL",
        "category": "Databases",
        "skill_type": "technical",
        "aliases": ["postgres", "psql"],
        "related": ["SQL", "Database Design", "Django"],
        "resources": [
            {"title": "PostgreSQL Tutorial", "provider": "postgresqltutorial.com", "url": "https://www.postgresqltutorial.com/", "type": "Tutorial"},
        ],
    },
    {
        "name": "Redis",
        "category": "Databases",
        "skill_type": "technical",
        "aliases": ["caching"],
        "related": ["System Design", "Microservices", "Docker"],
        "resources": [
            {"title": "Redis University", "provider": "Redis", "url": "https://redis.io/learn/", "type": "Course"},
        ],
    },
    # AI & Data Science
    {
        "name": "Machine Learning",
        "category": "AI & Data Science",
        "skill_type": "technical",
        "aliases": ["ml", "scikit-learn", "sklearn", "supervised learning"],
        "related": ["Python", "Deep Learning", "Pandas", "NLP"],
        "resources": [
            {"title": "Intro to Machine Learning", "provider": "Kaggle Learn", "url": "https://www.kaggle.com/learn/intro-to-machine-learning", "type": "Course"},
        ],
    },
    {
        "name": "Deep Learning",
        "category": "AI & Data Science",
        "skill_type": "technical",
        "aliases": ["pytorch", "tensorflow", "keras", "neural networks"],
        "related": ["Machine Learning", "Python", "NLP", "Computer Vision"],
        "resources": [
            {"title": "PyTorch Tutorials", "provider": "PyTorch", "url": "https://pytorch.org/tutorials/", "type": "Documentation"},
        ],
    },
    {
        "name": "NLP",
        "category": "AI & Data Science",
        "skill_type": "technical",
        "aliases": ["natural language processing", "spacy", "hugging face", "transformers", "llm", "rag"],
        "related": ["Python", "Machine Learning", "Deep Learning"],
        "resources": [
            {"title": "Hugging Face NLP Course", "provider": "Hugging Face", "url": "https://huggingface.co/learn/nlp-course", "type": "Course"},
        ],
    },
    {
        "name": "Pandas",
        "category": "AI & Data Science",
        "skill_type": "technical",
        "aliases": ["numpy", "data analysis", "eda"],
        "related": ["Python", "Machine Learning", "SQL"],
        "resources": [
            {"title": "Pandas User Guide", "provider": "pydata.org", "url": "https://pandas.pydata.org/docs/user_guide/index.html", "type": "Documentation"},
        ],
    },
    # Cloud & DevOps
    {
        "name": "Docker",
        "category": "Cloud & DevOps",
        "skill_type": "technical",
        "aliases": ["containerization", "docker compose", "dockerfile"],
        "related": ["Kubernetes", "CI/CD", "Linux", "Cloud (AWS/GCP/Azure)"],
        "resources": [
            {"title": "Docker Get Started", "provider": "Docker", "url": "https://docs.docker.com/get-started/", "type": "Documentation"},
        ],
    },
    {
        "name": "Kubernetes",
        "category": "Cloud & DevOps",
        "skill_type": "technical",
        "aliases": ["k8s", "helm"],
        "related": ["Docker", "Cloud (AWS/GCP/Azure)", "Microservices", "CI/CD"],
        "resources": [
            {"title": "Kubernetes Basics", "provider": "kubernetes.io", "url": "https://kubernetes.io/docs/tutorials/kubernetes-basics/", "type": "Tutorial"},
        ],
    },
    {
        "name": "Cloud (AWS/GCP/Azure)",
        "category": "Cloud & DevOps",
        "skill_type": "technical",
        "aliases": ["aws", "amazon web services", "gcp", "google cloud", "azure", "ec2", "s3"],
        "related": ["Docker", "Terraform", "CI/CD", "Linux"],
        "resources": [
            {"title": "AWS Cloud Practitioner Essentials", "provider": "AWS Skill Builder", "url": "https://explore.skillbuilder.aws/", "type": "Course"},
        ],
    },
    {
        "name": "Git & GitHub",
        "category": "Cloud & DevOps",
        "skill_type": "technical",
        "aliases": ["git", "github", "gitlab", "version control"],
        "related": ["CI/CD", "Linux"],
        "resources": [
            {"title": "Pro Git Book", "provider": "git-scm.com", "url": "https://git-scm.com/book/en/v2", "type": "Book"},
        ],
    },
    {
        "name": "CI/CD",
        "category": "Cloud & DevOps",
        "skill_type": "technical",
        "aliases": ["github actions", "jenkins", "continuous integration", "devops"],
        "related": ["Docker", "Git & GitHub", "Automated Testing"],
        "resources": [
            {"title": "GitHub Actions Quickstart", "provider": "GitHub Docs", "url": "https://docs.github.com/en/actions/quickstart", "type": "Documentation"},
        ],
    },
    {
        "name": "Linux",
        "category": "Cloud & DevOps",
        "skill_type": "technical",
        "aliases": ["bash", "shell scripting", "ubuntu"],
        "related": ["Docker", "Git & GitHub", "Cloud (AWS/GCP/Azure)"],
        "resources": [
            {"title": "Linux Journey", "provider": "linuxjourney.com", "url": "https://linuxjourney.com/", "type": "Interactive"},
        ],
    },
    # CS Fundamentals & Testing
    {
        "name": "Data Structures & Algorithms",
        "category": "CS Fundamentals",
        "skill_type": "technical",
        "aliases": ["dsa", "algorithms", "data structures", "leetcode"],
        "related": ["Python", "C++", "Java", "System Design"],
        "resources": [
            {"title": "NeetCode Roadmap", "provider": "NeetCode", "url": "https://neetcode.io/roadmap", "type": "Roadmap"},
        ],
    },
    {
        "name": "System Design",
        "category": "CS Fundamentals",
        "skill_type": "technical",
        "aliases": ["software architecture", "scalability", "load balancing"],
        "related": ["Microservices", "Redis", "PostgreSQL", "Cloud (AWS/GCP/Azure)"],
        "resources": [
            {"title": "System Design Primer", "provider": "GitHub", "url": "https://github.com/donnemartin/system-design-primer", "type": "Guide"},
        ],
    },
    {
        "name": "Automated Testing",
        "category": "CS Fundamentals",
        "skill_type": "technical",
        "aliases": ["pytest", "jest", "unit testing", "integration testing", "playwright", "cypress"],
        "related": ["CI/CD", "Python", "TypeScript"],
        "resources": [
            {"title": "Pytest Getting Started", "provider": "pytest.org", "url": "https://docs.pytest.org/en/stable/getting-started.html", "type": "Documentation"},
        ],
    },
    # Soft Skills
    {
        "name": "Communication",
        "category": "Soft Skills",
        "skill_type": "soft",
        "aliases": ["technical writing", "presentation", "stakeholder communication"],
        "related": ["Team Collaboration", "Leadership"],
        "resources": [
            {"title": "Technical Writing Courses", "provider": "Google Developers", "url": "https://developers.google.com/tech-writing", "type": "Course"},
        ],
    },
    {
        "name": "Team Collaboration",
        "category": "Soft Skills",
        "skill_type": "soft",
        "aliases": ["teamwork", "agile", "scrum", "cross-functional"],
        "related": ["Communication", "Git & GitHub"],
        "resources": [
            {"title": "Agile Software Development Guide", "provider": "Atlassian", "url": "https://www.atlassian.com/agile", "type": "Guide"},
        ],
    },
    {
        "name": "Problem Solving",
        "category": "Soft Skills",
        "skill_type": "soft",
        "aliases": ["analytical thinking", "debugging", "critical thinking"],
        "related": ["Data Structures & Algorithms", "System Design"],
        "resources": [
            {"title": "Problem Solving Frameworks", "provider": "roadmap.sh", "url": "https://roadmap.sh/computer-science", "type": "Roadmap"},
        ],
    },
    {
        "name": "Leadership",
        "category": "Soft Skills",
        "skill_type": "soft",
        "aliases": ["mentoring", "project management", "ownership"],
        "related": ["Communication", "Team Collaboration"],
        "resources": [
            {"title": "Engineering Leadership Guides", "provider": "LeadDev", "url": "https://leaddev.com/", "type": "Guide"},
        ],
    },
]


SKILL_BY_LOWER: Dict[str, SkillEntry] = {}
for _entry in SKILL_CATALOG:
    SKILL_BY_LOWER[_entry["name"].lower()] = _entry
    for _alias in _entry["aliases"]:
        SKILL_BY_LOWER[_alias.lower()] = _entry


def canonicalize_skill(raw_name: str) -> SkillEntry | None:
    """Resolve a raw skill string or alias into a canonical SkillEntry if known."""
    return SKILL_BY_LOWER.get(raw_name.strip().lower())


def get_resources_for_skill(skill_name: str) -> List[ResourceEntry]:
    entry = canonicalize_skill(skill_name)
    if entry:
        return entry["resources"]
    return [
        {
            "title": f"Explore {skill_name} Developer Roadmap",
            "provider": "roadmap.sh",
            "url": "https://roadmap.sh/",
            "type": "Roadmap",
        }
    ]
