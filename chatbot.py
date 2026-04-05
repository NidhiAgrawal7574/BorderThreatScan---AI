import sqlite3
import requests

def get_full_db_context():
    conn = sqlite3.connect('threats.db')
    c = conn.cursor()

    c.execute("SELECT threat_label, COUNT(*) FROM predictions GROUP BY threat_label")
    stats = dict(c.fetchall())

    c.execute("""SELECT location_zone, threat_label, COUNT(*) 
                 FROM predictions 
                 GROUP BY location_zone, threat_label 
                 ORDER BY location_zone""")
    zone_breakdown = c.fetchall()

    c.execute("""SELECT location_zone, COUNT(*) as cnt 
                 FROM predictions WHERE threat_label='HIGH' 
                 GROUP BY location_zone ORDER BY cnt DESC LIMIT 1""")
    top_zone = c.fetchone()

    c.execute("""SELECT time_of_day, COUNT(*) as cnt 
                 FROM predictions WHERE threat_label='HIGH' 
                 GROUP BY time_of_day ORDER BY cnt DESC LIMIT 1""")
    top_hour = c.fetchone()

    c.execute("""SELECT weather_condition, COUNT(*) as cnt 
                 FROM predictions WHERE threat_label='HIGH' 
                 GROUP BY weather_condition ORDER BY cnt DESC""")
    weather_stats = c.fetchall()

    c.execute("""SELECT time_of_day, COUNT(*) as cnt 
                 FROM predictions WHERE threat_label='HIGH' 
                 AND (time_of_day >= 22 OR time_of_day <= 5)
                 GROUP BY time_of_day""")
    night_threats = c.fetchall()

    c.execute("""SELECT carrying_equipment, COUNT(*) 
                 FROM predictions WHERE threat_label='HIGH' 
                 GROUP BY carrying_equipment""")
    equipment_stats = dict(c.fetchall())

    c.execute("""SELECT location_zone, AVG(group_size), AVG(prior_incidents)
                 FROM predictions WHERE threat_label='HIGH'
                 GROUP BY location_zone""")
    zone_averages = c.fetchall()

    c.execute("SELECT * FROM predictions ORDER BY id DESC LIMIT 10")
    recent = c.fetchall()

    c.execute("SELECT COUNT(*) FROM predictions WHERE DATE(timestamp) = DATE('now')")
    today_count = c.fetchone()[0]

    c.execute("""SELECT threat_label, COUNT(*) FROM predictions 
                 WHERE DATE(timestamp) = DATE('now')
                 GROUP BY threat_label""")
    today_stats = dict(c.fetchall())

    conn.close()
    return {
        'stats': stats,
        'zone_breakdown': zone_breakdown,
        'top_zone': top_zone,
        'top_hour': top_hour,
        'weather_stats': weather_stats,
        'night_threats': night_threats,
        'equipment_stats': equipment_stats,
        'zone_averages': zone_averages,
        'recent': recent,
        'today_count': today_count,
        'today_stats': today_stats
    }


def build_context_text(ctx):
    stats        = ctx['stats']
    total        = sum(stats.values())
    today_stats  = ctx['today_stats']

    zone_text = ""
    zone_dict = {}
    for zone, level, count in ctx['zone_breakdown']:
        if zone not in zone_dict:
            zone_dict[zone] = {}
        zone_dict[zone][level] = count
    for zone, levels in zone_dict.items():
        h = levels.get('HIGH', 0)
        m = levels.get('MEDIUM', 0)
        l = levels.get('LOW', 0)
        zone_text += f"  {zone}: HIGH={h}, MEDIUM={m}, LOW={l}\n"

    weather_text = ""
    for w, cnt in ctx['weather_stats']:
        weather_text += f"  {w}: {cnt} HIGH threats\n"

    night_count = sum(cnt for _, cnt in ctx['night_threats'])

    equip_with    = ctx['equipment_stats'].get(1, 0)
    equip_without = ctx['equipment_stats'].get(0, 0)

    zone_avg_text = ""
    for zone, avg_group, avg_prior in ctx['zone_averages']:
        zone_avg_text += (f"  {zone}: avg group size={avg_group:.1f}, "
                          f"avg prior incidents={avg_prior:.1f}\n")

    recent_text = ""
    for r in ctx['recent']:
        recent_text += (f"  ID {r[0]} | {r[1]} | {r[10]} threat | "
                        f"Zone {r[6]} | {r[2]:02d}:00 | "
                        f"Group {r[3]} | Weather {r[5]} | "
                        f"Confidence {r[11]:.1f}%\n")

    return f"""
COMPLETE BORDER THREAT DATABASE SUMMARY:

OVERALL STATISTICS:
- Total predictions logged: {total}
- HIGH threats: {stats.get('HIGH', 0)}
- MEDIUM threats: {stats.get('MEDIUM', 0)}
- LOW threats: {stats.get('LOW', 0)}
- Today's scans: {ctx['today_count']} (HIGH={today_stats.get('HIGH',0)}, MEDIUM={today_stats.get('MEDIUM',0)}, LOW={today_stats.get('LOW',0)})

ZONE-WISE BREAKDOWN:
{zone_text}
MOST DANGEROUS ZONE: {ctx['top_zone'][0] if ctx['top_zone'] else 'N/A'} with {ctx['top_zone'][1] if ctx['top_zone'] else 0} HIGH threats

AVERAGE PROFILE OF HIGH-THREAT INCIDENTS PER ZONE:
{zone_avg_text}

WEATHER PATTERNS (HIGH threats only):
{weather_text}

NIGHT-TIME HIGH THREATS (22:00-05:00): {night_count} incidents

PEAK DANGER HOUR: {ctx['top_hour'][0] if ctx['top_hour'] else 'N/A'}:00 hrs

EQUIPMENT CORRELATION (HIGH threats):
- With equipment: {equip_with} incidents
- Without equipment: {equip_without} incidents

LAST 10 DETECTIONS:
{recent_text}"""


def ask_chatbot(question, chat_history):
    ctx          = get_full_db_context()
    context_text = build_context_text(ctx)

    history_text = ""
    for msg in chat_history[-6:]:
        role = "User" if msg['role'] == 'user' else "Assistant"
        history_text += f"{role}: {msg['content']}\n"

    full_prompt = f"""You are BorderScan AI, an intelligent border security analyst.
You have full access to the threat detection database. Answer questions accurately using the data below.
Be concise, professional, and direct. Use military/security terminology where appropriate.
Keep responses under 200 words. Never say you don't have data if it is listed below.

{context_text}

Conversation history:
{history_text}
User: {question}
BorderScan AI:"""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "gemma3:1b",
                "prompt": full_prompt,
                "stream": False
            },
            timeout=45
        )
        if response.status_code == 200:
            result = response.json().get("response", "").strip()
            if result:
                return result, "ollama"
    except Exception:
        pass

    return get_fallback_response(question, ctx), "fallback"


def get_fallback_response(question, ctx):
    stats  = ctx['stats']
    total  = sum(stats.values())
    q      = question.lower()

    if any(w in q for w in ['high', 'dangerous', 'worst', 'most']):
        return (f"Highest risk zone: {ctx['top_zone'][0] if ctx['top_zone'] else 'N/A'} "
                f"with {ctx['top_zone'][1] if ctx['top_zone'] else 0} HIGH threat detections. "
                f"Total HIGH threats logged: {stats.get('HIGH', 0)} out of {total} scans.")

    if any(w in q for w in ['zone', 'area', 'sector']):
        zone_dict = {}
        for zone, level, count in ctx['zone_breakdown']:
            if zone not in zone_dict:
                zone_dict[zone] = {}
            zone_dict[zone][level] = count
        result = "Zone threat breakdown: "
        for z, levels in zone_dict.items():
            result += f"{z}(H:{levels.get('HIGH',0)} M:{levels.get('MEDIUM',0)} L:{levels.get('LOW',0)}) "
        return result

    if any(w in q for w in ['time', 'hour', 'when', 'night', 'peak']):
        return (f"Peak danger hour: {ctx['top_hour'][0] if ctx['top_hour'] else 'N/A'}:00 hrs. "
                f"Night operations (22:00-05:00) show elevated risk patterns.")

    if any(w in q for w in ['weather', 'condition', 'storm', 'fog']):
        if ctx['weather_stats']:
            top_w = ctx['weather_stats'][0]
            return f"Highest threat weather condition: {top_w[0]} with {top_w[1]} HIGH threat incidents."

    if any(w in q for w in ['today', 'recent', 'latest', 'last']):
        return (f"Today: {ctx['today_count']} scans logged. "
                f"Recent activity: {ctx['today_stats'].get('HIGH',0)} HIGH, "
                f"{ctx['today_stats'].get('MEDIUM',0)} MEDIUM, "
                f"{ctx['today_stats'].get('LOW',0)} LOW.")

    if any(w in q for w in ['total', 'count', 'how many', 'summary']):
        return (f"Database summary: {total} total predictions. "
                f"HIGH: {stats.get('HIGH',0)}, "
                f"MEDIUM: {stats.get('MEDIUM',0)}, "
                f"LOW: {stats.get('LOW',0)}.")

    return ("BorderScan AI ready. Ask about threat statistics, zone analysis, "
            "weather patterns, time patterns, or equipment correlation.")