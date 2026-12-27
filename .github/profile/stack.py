"""Tools verified in project manifests, source files and documentation."""

AREAS = [
    ("code", "Languages", ["Python", "JavaScript", "SQL", "HTML", "CSS", "PowerShell"]),
    ("web", "Frontend", ["React", "Vite", "Tailwind CSS", "Framer Motion", "Three.js", "WebGL 2"]),
    ("server", "Backend", ["Node.js", "Express", "FastAPI", "Socket.IO", "WebSockets", "SQLAlchemy"]),
    ("ai", "AI & agents", ["LangGraph", "LangChain", "Ollama", "Gemini", "FastMCP", "Langfuse", "Streamlit"]),
    ("vision", "Vision & desktop", ["OpenCV", "MediaPipe", "PyAutoGUI", "PySide6", "PyQt5", "Web Speech API"]),
    ("data", "Data & storage", ["PostgreSQL", "PostGIS", "MongoDB", "SQLite", "Redis", "MinIO"]),
    ("tools", "Tools & automation", ["Docker Compose", "GitHub Actions", "n8n", "pytest", "Playwright", "Blender"]),
]

STACKS = {
    "Rabu-companion": [
        "Python", "PySide6", "SQLite", "Ollama", "Gemini", "PyInstaller", "Blender",
        "PowerShell", "pytest", "GitHub Actions",
    ],
    "JeevSeva": [
        "JavaScript", "React", "Vite", "Tailwind CSS", "Framer Motion", "Leaflet",
        "Node.js", "Express", "MongoDB", "Mongoose", "Socket.IO", "JWT",
    ],
    "Satpura-Life-Line-Web-Game": [
        "JavaScript", "HTML", "CSS", "Three.js", "WebGL 2", "Web Audio API",
        "esbuild", "Playwright", "GitHub Pages",
    ],
    "resume-jd-agent-capstone": [
        "Python", "Streamlit", "LangGraph", "LangChain", "Ollama", "Qwen3",
        "FastMCP", "Langfuse", "Pydantic", "pytest",
    ],
    "Hand-gesture-control": [
        "Python", "OpenCV", "MediaPipe", "PyAutoGUI", "Tkinter", "pytest", "GitHub Actions",
    ],
    "git-to-linkden-automation": [
        "JavaScript", "Node.js", "n8n", "Docker Compose", "Gemini", "Telegram Bot API",
        "GitHub webhooks", "Cloudflare Tunnel",
    ],
    "Virtual-Companion-Rabu": [
        "Python", "PyQt5", "Qt WebEngine", "SQLite", "pyttsx3",
    ],
    "voice-enabled-chess": [
        "JavaScript", "HTML", "CSS", "Web Speech API", "chess.js", "Chessboard.js", "jQuery",
    ],
}

# Selected contributions are part of Harsh's experience, outside the star count.
CONTRIBUTIONS = {
    "last-mile-delivery-platform/tree/publish-to-harsh241104": (
        "Last-mile delivery", [
            "Python", "FastAPI", "SQL", "SQLAlchemy", "asyncpg", "PostgreSQL", "PostGIS",
            "Redis", "MinIO", "WebSockets", "OSRM", "VROOM", "Nominatim", "Docker Compose",
        ],
    ),
    "driver-app": ("Driver app", ["JavaScript", "Node.js", "Express", "Vite", "PostgreSQL"]),
    "shopledger-legacy-workshop": ("ShopLedger workshop", ["JavaScript", "Node.js", "Express"]),
}


def technologies(repo):
    """Merge verified tools with live GitHub metadata without printing arbitrary topics."""
    tools = list(STACKS.get(repo["name"], []))
    if repo["language"] and repo["language"] not in tools:
        tools.append(repo["language"])
    tags = set(repo.get("topics", []))
    for _, _, group in AREAS:
        for tool in group:
            slug = tool.lower().replace(".", "").replace(" ", "-")
            if tool not in tools and (slug in tags or slug.replace("-", "") in tags):
                tools.append(tool)
    return tools
