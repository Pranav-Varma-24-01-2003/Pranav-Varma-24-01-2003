import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_ACTOR", "Pranav-Varma-24-01-2003")
OUTPUT_PATH = os.path.join("assets", "terminal-card.svg")


def fetch_json(url: str):
    headers = {
        "User-Agent": "pranav-profile-card-generator",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_stats(username: str):
    user = fetch_json(f"https://api.github.com/users/{username}")
    repos = fetch_json(f"https://api.github.com/users/{username}/repos?per_page=100")

    non_fork = [r for r in repos if not r.get("fork")]
    total_stars = sum(r.get("stargazers_count", 0) for r in non_fork)
    lang_counts: dict[str, int] = {}
    for r in non_fork:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1

    sorted_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)
    return {
        "name": user.get("name") or username,
        "public_repos": user.get("public_repos", len(non_fork)),
        "followers": user.get("followers", 0),
        "stars": total_stars,
        "langs": sorted_langs,
    }


def make_bar(pct: float, width: int = 190, color: str = "#38bdf8", y: int = 0, x: int = 0) -> str:
    filled = max(6, int(round((pct / 100.0) * width)))
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="8" rx="4" fill="#1e293b"/>'
        f'<rect x="{x}" y="{y}" width="{filled}" height="8" rx="4" fill="{color}">'
        f'<animate attributeName="width" from="0" to="{filled}" dur="0.9s" fill="freeze"/>'
        f'</rect>'
    )


def build_svg(stats: dict) -> str:
    lang_colors = {
        "C++": "#38bdf8",
        "Verilog": "#f472b6",
        "Jupyter Notebook": "#fbbf24",
        "Python": "#22c55e",
        "C": "#818cf8",
    }
    total_lang_repos = sum(c for _, c in stats["langs"]) or 1
    lang_rows = []
    for idx, (lang, count) in enumerate(stats["langs"][:4]):
        pct = (count / total_lang_repos) * 100.0
        color = lang_colors.get(lang, "#94a3b8")
        display_lang = "Python / Jupyter" if lang == "Jupyter Notebook" else lang
        y_base = 228 + idx * 30
        bar_svg = make_bar(pct, width=210, color=color, x=565, y=y_base - 9)
        lang_rows.append(
            f'<text x="415" y="{y_base}" fill="#cbd5e1" font-size="13" font-family="\'Fira Code\', monospace">{display_lang}</text>'
            f'{bar_svg}'
            f'<text x="790" y="{y_base}" fill="#94a3b8" font-size="12" font-family="\'Fira Code\', monospace" text-anchor="end">{pct:.0f}%</text>'
        )

    langs_svg = "\n  ".join(lang_rows)
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="390" viewBox="0 0 840 390" role="img" aria-label="Pranav Varma interactive terminal profile card">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b1120"/>
      <stop offset="60%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#172554"/>
    </linearGradient>
    <linearGradient id="accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#818cf8"/>
      <stop offset="100%" stop-color="#f472b6"/>
    </linearGradient>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <!-- Outer Card -->
  <rect x="2" y="2" width="836" height="386" rx="16" fill="url(#bg)" stroke="#334155" stroke-width="1.5"/>

  <!-- Top Bar -->
  <rect x="2" y="2" width="836" height="40" rx="16" fill="#0f172a" fill-opacity="0.95"/>
  <rect x="2" y="26" width="836" height="16" fill="#0f172a" fill-opacity="0.95"/>
  <line x1="2" y1="42" x2="838" y2="42" stroke="#1e293b" stroke-width="1.5"/>

  <!-- Window Dots -->
  <circle cx="28" cy="22" r="6" fill="#ff5f56"/>
  <circle cx="48" cy="22" r="6" fill="#ffbd2e"/>
  <circle cx="68" cy="22" r="6" fill="#27c93f"/>
  <text x="420" y="27" text-anchor="middle" fill="#94a3b8" font-size="13" font-family="'Fira Code', Consolas, monospace">pranav@github: ~/optimizations-and-systems</text>

  <!-- Live Status Dot -->
  <circle cx="725" cy="22" r="4.5" fill="#22c55e" filter="url(#glow)">
    <animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="738" y="26" fill="#86efac" font-size="11.5" font-family="'Fira Code', monospace">live · auto-sync</text>

  <!-- Accent Strip -->
  <rect x="34" y="64" width="772" height="2" rx="1" fill="url(#accent)" opacity="0.8"/>

  <!-- Left Column: Terminal / Neofetch Info -->
  <text x="38" y="96" fill="#38bdf8" font-size="14" font-family="'Fira Code', Consolas, monospace" font-weight="600">$ cat profile.spec</text>

  <text x="38" y="130" fill="#818cf8" font-size="13" font-family="'Fira Code', monospace">Name</text>
  <text x="155" y="130" fill="#f8fafc" font-size="13" font-family="'Fira Code', monospace">{stats["name"]}</text>

  <text x="38" y="158" fill="#818cf8" font-size="13" font-family="'Fira Code', monospace">Focus</text>
  <text x="155" y="158" fill="#e2e8f0" font-size="13" font-family="'Fira Code', monospace">Algorithms · Optimization</text>

  <text x="38" y="186" fill="#818cf8" font-size="13" font-family="'Fira Code', monospace">Systems</text>
  <text x="155" y="186" fill="#e2e8f0" font-size="13" font-family="'Fira Code', monospace">C++ Solvers &amp; OS Sims</text>

  <text x="38" y="214" fill="#818cf8" font-size="13" font-family="'Fira Code', monospace">Hardware</text>
  <text x="155" y="214" fill="#e2e8f0" font-size="13" font-family="'Fira Code', monospace">Verilog · Pipelined MIPS</text>

  <text x="38" y="242" fill="#818cf8" font-size="13" font-family="'Fira Code', monospace">AI / ML</text>
  <text x="155" y="242" fill="#e2e8f0" font-size="13" font-family="'Fira Code', monospace">Transformers · RAG · CV</text>

  <text x="38" y="270" fill="#818cf8" font-size="13" font-family="'Fira Code', monospace">Workflow</text>
  <text x="155" y="270" fill="#38bdf8" font-size="13" font-family="'Fira Code', monospace">Baseline → Prune → Stress</text>

  <!-- Vertical Divider -->
  <line x1="388" y1="84" x2="388" y2="338" stroke="#1e293b" stroke-width="1.5"/>

  <!-- Right Column: KPI Pills + Animated Language Bars -->
  <text x="415" y="96" fill="#f472b6" font-size="14" font-family="'Fira Code', Consolas, monospace" font-weight="600">$ gh stats --live</text>

  <!-- KPI Cards -->
  <rect x="415" y="114" width="118" height="62" rx="10" fill="#0f172a" stroke="#334155" stroke-width="1"/>
  <text x="474" y="141" text-anchor="middle" fill="#38bdf8" font-size="22" font-family="'Fira Code', monospace" font-weight="700">{stats["public_repos"]}</text>
  <text x="474" y="162" text-anchor="middle" fill="#94a3b8" font-size="11" font-family="'Fira Code', monospace">PUBLIC REPOS</text>

  <rect x="546" y="114" width="118" height="62" rx="10" fill="#0f172a" stroke="#334155" stroke-width="1"/>
  <text x="605" y="141" text-anchor="middle" fill="#fbbf24" font-size="22" font-family="'Fira Code', monospace" font-weight="700">{stats["stars"]}</text>
  <text x="605" y="162" text-anchor="middle" fill="#94a3b8" font-size="11" font-family="'Fira Code', monospace">TOTAL STARS</text>

  <rect x="677" y="114" width="118" height="62" rx="10" fill="#0f172a" stroke="#334155" stroke-width="1"/>
  <text x="736" y="141" text-anchor="middle" fill="#22c55e" font-size="22" font-family="'Fira Code', monospace" font-weight="700">{stats["followers"]}</text>
  <text x="736" y="162" text-anchor="middle" fill="#94a3b8" font-size="11" font-family="'Fira Code', monospace">FOLLOWERS</text>

  <!-- Language Breakdown -->
  <text x="415" y="202" fill="#94a3b8" font-size="11.5" font-family="'Fira Code', monospace" letter-spacing="1">REPO LANGUAGE MIX</text>
  {langs_svg}

  <!-- Bottom Prompt Line -->
  <line x1="34" y1="338" x2="806" y2="338" stroke="#1e293b" stroke-width="1"/>
  <text x="38" y="365" fill="#22c55e" font-size="13" font-family="'Fira Code', Consolas, monospace">&gt;_</text>
  <text x="62" y="365" fill="#cbd5e1" font-size="13" font-family="'Fira Code', Consolas, monospace">always stress-testing edge cases &amp; chasing faster runtimes</text>
  <rect x="526" y="352" width="9" height="16" fill="#38bdf8">
    <animate attributeName="opacity" values="1;0;1" dur="1.05s" repeatCount="indefinite"/>
  </rect>
  <text x="802" y="365" text-anchor="end" fill="#64748b" font-size="11" font-family="'Fira Code', monospace">updated {updated}</text>
</svg>
'''


def main():
    stats = get_stats(USERNAME)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(build_svg(stats))
    print(f"Generated {OUTPUT_PATH} for {USERNAME}: {stats}")


if __name__ == "__main__":
    main()
