import streamlit as st
import pandas as pd
import requests
import json
import re
from datetime import datetime

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Monday AI Dashboard", page_icon="⚡", layout="wide")

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:#e8e6f0; }

.stApp {
    background:#0d0d14;
    background-image:
        radial-gradient(ellipse 80% 60% at 10% -10%,rgba(99,60,255,.18) 0%,transparent 60%),
        radial-gradient(ellipse 60% 50% at 90% 110%,rgba(0,200,150,.10) 0%,transparent 55%);
}
#MainMenu,footer,header{visibility:hidden}
.block-container{padding:2rem 3rem 4rem;max-width:1400px}

/* ── header ── */
.dash-header{display:flex;align-items:center;gap:1rem;padding:1.6rem 0 2.4rem;
  border-bottom:1px solid rgba(255,255,255,.07);margin-bottom:2.5rem}
.dash-header .logo{width:44px;height:44px;background:linear-gradient(135deg,#633cff,#00c896);
  border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:1.3rem}
.dash-header h1{font-family:'Syne',sans-serif;font-size:1.55rem;font-weight:800;
  letter-spacing:-.02em;margin:0;
  background:linear-gradient(90deg,#fff 0%,#a78bfa 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent}
.dash-header .subtitle{font-size:.78rem;color:rgba(255,255,255,.35);
  font-family:'DM Mono',monospace;letter-spacing:.08em;text-transform:uppercase;margin-top:.15rem}

/* ── section labels ── */
.section-label{font-family:'DM Mono',monospace;font-size:.7rem;letter-spacing:.14em;
  text-transform:uppercase;color:#633cff;margin-bottom:.8rem;
  display:flex;align-items:center;gap:.5rem}
.section-label::after{content:'';flex:1;height:1px;background:rgba(99,60,255,.25)}
.section-title{font-family:'Syne',sans-serif;font-size:1.25rem;font-weight:700;
  color:#fff;margin-bottom:1.2rem;letter-spacing:-.01em}

/* ── metric card ── */
.metric-card{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);
  border-radius:16px;padding:1.4rem 1.6rem;position:relative;overflow:hidden;transition:border-color .2s}
.metric-card::before{content:'';position:absolute;inset:0;
  background:linear-gradient(135deg,rgba(99,60,255,.06) 0%,transparent 60%);pointer-events:none}
.metric-card:hover{border-color:rgba(99,60,255,.35)}
.metric-card .mc-label{font-family:'DM Mono',monospace;font-size:.68rem;letter-spacing:.1em;
  text-transform:uppercase;color:rgba(255,255,255,.4);margin-bottom:.5rem}
.metric-card .mc-value{font-family:'Syne',sans-serif;font-size:2.4rem;font-weight:800;color:#fff;line-height:1}
.metric-card .mc-sub{font-size:.75rem;color:rgba(255,255,255,.35);margin-top:.3rem}
.metric-card .mc-accent{width:32px;height:3px;border-radius:2px;margin-top:.7rem}

/* ── info / update cards ── */
.info-card{background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.07);
  border-radius:12px;padding:1rem 1.2rem;margin-bottom:.6rem}
.info-card .ic-title{font-family:'Syne',sans-serif;font-size:.9rem;font-weight:700;color:#fff;margin-bottom:.3rem}
.info-card .ic-meta{font-family:'DM Mono',monospace;font-size:.68rem;color:rgba(255,255,255,.35);letter-spacing:.05em}

.update-card{background:rgba(255,255,255,.03);border-left:2px solid #633cff;
  border-radius:0 10px 10px 0;padding:.75rem 1rem;margin-bottom:.5rem}
.update-card .uc-author{font-family:'DM Mono',monospace;font-size:.68rem;
  color:#a78bfa;letter-spacing:.05em;margin-bottom:.25rem}
.update-card .uc-body{font-size:.82rem;color:rgba(255,255,255,.75)}
.update-card .uc-time{font-family:'DM Mono',monospace;font-size:.62rem;
  color:rgba(255,255,255,.25);margin-top:.25rem}

.group-pill{display:inline-block;padding:.2rem .7rem;border-radius:100px;
  font-family:'DM Mono',monospace;font-size:.7rem;letter-spacing:.05em;margin:.2rem;
  border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.05);color:rgba(255,255,255,.7)}

.styled-divider{height:1px;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.08),transparent);margin:2.5rem 0}

/* ── CHAT SECTION ── */
.chat-outer{background:rgba(255,255,255,.025);border:1px solid rgba(255,255,255,.09);
  border-radius:24px;padding:1.5rem 1.5rem .5rem;margin-top:.5rem}

/* suggestion chips */
.chip-row{display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:1.2rem}
.chip{display:inline-flex;align-items:center;gap:.35rem;
  background:rgba(99,60,255,.12);border:1px solid rgba(99,60,255,.25);
  border-radius:100px;padding:.3rem .9rem;font-size:.75rem;
  color:#a78bfa;cursor:pointer;transition:background .2s}
.chip:hover{background:rgba(99,60,255,.22)}

/* rich response bubble */
.rich-bubble{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.09);
  border-radius:16px;padding:1.1rem 1.3rem;margin:.4rem 0 .8rem}
.rb-header{display:flex;align-items:center;gap:.6rem;margin-bottom:.8rem}
.rb-icon{font-size:1.3rem}
.rb-title{font-family:'Syne',sans-serif;font-size:1rem;font-weight:700;color:#fff}
.rb-tag{font-family:'DM Mono',monospace;font-size:.62rem;letter-spacing:.08em;
  text-transform:uppercase;color:#633cff;background:rgba(99,60,255,.12);
  border-radius:100px;padding:.15rem .55rem}

/* kv rows inside bubble */
.kv-row{display:flex;align-items:baseline;gap:.5rem;padding:.35rem 0;
  border-bottom:1px solid rgba(255,255,255,.05)}
.kv-row:last-child{border-bottom:none}
.kv-key{font-family:'DM Mono',monospace;font-size:.7rem;color:rgba(255,255,255,.4);
  min-width:130px;flex-shrink:0;letter-spacing:.04em}
.kv-val{font-size:.82rem;color:rgba(255,255,255,.85)}

/* bar inside bubble */
.mini-bar-wrap{margin:.6rem 0 .2rem}
.mini-bar-label{display:flex;justify-content:space-between;
  font-family:'DM Mono',monospace;font-size:.66rem;color:rgba(255,255,255,.45);margin-bottom:.2rem}
.mini-bar-bg{background:rgba(255,255,255,.07);border-radius:4px;height:8px;overflow:hidden}
.mini-bar-fill{height:100%;border-radius:4px;
  background:linear-gradient(90deg,#633cff,#a78bfa);transition:width .6s ease}

/* misc */
[data-testid="stChatMessage"]{background:transparent!important;
  border-radius:12px;padding:.5rem .75rem;margin-bottom:.25rem}
[data-testid="stChatInput"]{border-radius:14px!important;
  background:rgba(255,255,255,.05)!important;border:1px solid rgba(255,255,255,.1)!important}
[data-testid="stChatInput"]:focus-within{border-color:rgba(99,60,255,.5)!important;
  box-shadow:0 0 0 3px rgba(99,60,255,.12)!important}

.stDataFrame{border-radius:12px;overflow:hidden;border:1px solid rgba(255,255,255,.07)!important}
.stDataFrame thead th{background:rgba(99,60,255,.15)!important;
  font-family:'DM Mono',monospace;font-size:.72rem;letter-spacing:.06em;color:#a78bfa!important}
.stDataFrame tbody td{font-size:.82rem;color:rgba(255,255,255,.75)!important}

.stTabs [data-baseweb="tab-list"]{background:rgba(255,255,255,.03);
  border-radius:10px;padding:4px;gap:4px;border:1px solid rgba(255,255,255,.07)}
.stTabs [data-baseweb="tab"]{border-radius:7px!important;
  font-family:'DM Mono',monospace;font-size:.72rem;letter-spacing:.06em;
  color:rgba(255,255,255,.45)!important;padding:.45rem 1rem!important}
.stTabs [aria-selected="true"]{background:rgba(99,60,255,.25)!important;color:#a78bfa!important}
.stTabs [data-baseweb="tab-panel"]{padding-top:1.5rem!important}

.stExpander{border:1px solid rgba(255,255,255,.08)!important;
  border-radius:12px!important;background:rgba(255,255,255,.02)!important}
details summary{font-family:'DM Mono',monospace;font-size:.78rem;color:rgba(255,255,255,.6)!important}

.status-badge{display:inline-flex;align-items:center;gap:.4rem;
  background:rgba(0,200,150,.1);border:1px solid rgba(0,200,150,.25);
  border-radius:100px;padding:.25rem .75rem;
  font-family:'DM Mono',monospace;font-size:.65rem;letter-spacing:.08em;
  color:#00c896;text-transform:uppercase}
.status-badge .dot{width:6px;height:6px;background:#00c896;border-radius:50%;animation:pulse 2s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
.stSpinner > div{border-top-color:#633cff!important}
</style>
""", unsafe_allow_html=True)

API_KEY        = "eyJhbGciOiJIUzI1NiJ9.eyJ0aWQiOjYzMTAyNDc2OCwiYWFpIjoxMSwidWlkIjoxMDA4MTI5NzcsImlhZCI6IjIwMjYtMDMtMTBUMDc6MTU6MzQuMDAwWiIsInBlciI6Im1lOndyaXRlIiwiYWN0aWQiOjM0MTUzNDMwLCJyZ24iOiJhcHNlMiJ9.ktw2T8JBveGJDMOV9X8HRGPbzOdFevXRBaBjx_pXboM"
ANTHROPIC_KEY  = ""          # ← paste your Anthropic key here for AI chat
DEALS_ID       = 5027111933
WORK_ID        = 5027111867
MON_URL        = "https://api.monday.com/v2"
ANT_URL        = "https://api.anthropic.com/v1/messages"
MON_HEADERS    = {"Authorization": API_KEY, "Content-Type": "application/json", "API-Version": "2024-01"}

def gql(query: str) -> dict:
    try:
        r = requests.post(MON_URL, json={"query": query}, headers=MON_HEADERS, timeout=15)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def safe_list(data, *keys):
    """Safely navigate nested dicts."""
    for k in keys:
        if not isinstance(data, dict):
            return []
        data = data.get(k, {})
    return data if isinstance(data, list) else []



def fetch_account() -> dict:
    d = gql("{ account { id name slug tier logo plan { max_users } } }")
    return (d.get("data") or {}).get("account", {})

def fetch_me() -> dict:
    d = gql("{ me { id name email is_admin title } }")
    return (d.get("data") or {}).get("me", {})

def fetch_workspaces() -> list:
    d = gql("{ workspaces { id name kind description } }")
    return safe_list(d, "data", "workspaces")

def fetch_board_meta(board_id: int) -> dict:
    q = f"""{{ boards(ids:{board_id}) {{
        id name description state board_kind items_count permissions
        owner {{ id name email }}
        workspace {{ id name }}
    }} }}"""
    d = gql(q)
    boards = safe_list(d, "data", "boards")
    return boards[0] if boards else {}

def fetch_groups(board_id: int) -> list:
    d = gql(f"{{ boards(ids:{board_id}) {{ groups {{ id title color position }} }} }}")
    boards = safe_list(d, "data", "boards")
    return boards[0].get("groups", []) if boards else []

def fetch_columns(board_id: int) -> list:
    d = gql(f"{{ boards(ids:{board_id}) {{ columns {{ id title type settings_str }} }} }}")
    boards = safe_list(d, "data", "boards")
    return boards[0].get("columns", []) if boards else []

def fetch_items_full(board_id: int):
    q = f"""{{
      boards(ids:{board_id}) {{
        items_page(limit:200) {{
          items {{
            id name state created_at updated_at
            group {{ id title color }}
            column_values {{ id text value column {{ id title type }} }}
            subscribers {{ id name email }}
            subitems {{ id name state }}
          }}
        }}
      }}
    }}"""
    d = gql(q)
    boards = safe_list(d, "data", "boards")
    if not boards:
        return pd.DataFrame(), []
    items = boards[0].get("items_page", {}).get("items", [])
    rows = []
    for item in items:
        row = {
            "_id":         item["id"],
            "Item Name":   item["name"],
            "State":       item.get("state", ""),
            "Group":       (item.get("group") or {}).get("title", ""),
            "Created At":  item.get("created_at", ""),
            "Updated At":  item.get("updated_at", ""),
            "Subscribers": len(item.get("subscribers", [])),
            "Subitems":    len(item.get("subitems", [])),
        }
        for cv in item.get("column_values", []):
            if cv.get("text"):
                row[cv["column"]["title"]] = cv["text"]
        rows.append(row)
    return pd.DataFrame(rows), items

def fetch_updates(board_id: int, limit: int = 40) -> list:
    q = f"""{{
      boards(ids:{board_id}) {{
        items_page(limit:60) {{
          items {{
            name
            updates(limit:3) {{
              id body created_at
              creator {{ name email }}
              replies {{ id body created_at creator {{ name }} }}
              assets {{ id name file_extension public_url }}
            }}
          }}
        }}
      }}
    }}"""
    d = gql(q)
    boards = safe_list(d, "data", "boards")
    if not boards:
        return []
    updates = []
    for item in boards[0].get("items_page", {}).get("items", []):
        for u in item.get("updates", []):
            updates.append({
                "item":    item["name"],
                "author":  (u.get("creator") or {}).get("name", "Unknown"),
                "email":   (u.get("creator") or {}).get("email", ""),
                "body":    u.get("body", ""),
                "created": u.get("created_at", ""),
                "replies": len(u.get("replies", [])),
                "assets":  len(u.get("assets", [])),
            })
    updates.sort(key=lambda x: x["created"], reverse=True)
    return updates[:limit]

def fetch_users() -> list:
    d = gql("{ users { id name email is_admin is_guest created_at title teams { id name } } }")
    return safe_list(d, "data", "users")

def fetch_tags(board_id: int) -> list:
    d = gql(f"{{ boards(ids:{board_id}) {{ tags {{ id name color }} }} }}")
    boards = safe_list(d, "data", "boards")
    return boards[0].get("tags", []) if boards else []

def fetch_webhooks(board_id: int) -> list:
    d = gql(f"{{ webhooks(board_id:{board_id}) {{ id event config board_id }} }}")
    return safe_list(d, "data", "webhooks")

def fetch_notifications() -> list:
    d = gql("{ me { id } }")          # placeholder — notifications need OAuth scope
    return []

@st.cache_data(ttl=120, show_spinner=False)
def load_all():
    df_d, raw_d = fetch_items_full(DEALS_ID)
    df_w, raw_w = fetch_items_full(WORK_ID)
    return {
        "account":      fetch_account(),
        "me":           fetch_me(),
        "workspaces":   fetch_workspaces(),
        "deals_meta":   fetch_board_meta(DEALS_ID),
        "work_meta":    fetch_board_meta(WORK_ID),
        "deals_groups": fetch_groups(DEALS_ID),
        "work_groups":  fetch_groups(WORK_ID),
        "deals_cols":   fetch_columns(DEALS_ID),
        "work_cols":    fetch_columns(WORK_ID),
        "df_deals":     df_d,
        "df_work":      df_w,
        "raw_deals":    raw_d,
        "raw_work":     raw_w,
        "upd_deals":    fetch_updates(DEALS_ID),
        "upd_work":     fetch_updates(WORK_ID),
        "users":        fetch_users(),
        "tags_deals":   fetch_tags(DEALS_ID),
        "tags_work":    fetch_tags(WORK_ID),
        "hooks_deals":  fetch_webhooks(DEALS_ID),
        "hooks_work":   fetch_webhooks(WORK_ID),
    }

def fmt_date(iso: str) -> str:
    if not iso:
        return "—"
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%b %d, %Y  %H:%M")
    except Exception:
        return iso

def metric_card(label, value, sub="", accent="linear-gradient(90deg,#633cff,#a78bfa)"):
    return f"""<div class="metric-card">
        <div class="mc-label">{label}</div>
        <div class="mc-value">{value}</div>
        {"<div class='mc-sub'>"+str(sub)+"</div>" if sub else ""}
        <div class="mc-accent" style="background:{accent}"></div>
    </div>"""

def mini_bars(series: pd.Series, color="#633cff") -> str:
    top = series.head(8)
    mx  = top.max() if top.max() > 0 else 1
    html = '<div class="mini-bar-wrap">'
    for label, val in top.items():
        pct = round(val / mx * 100)
        html += f"""<div class="mini-bar-label"><span>{label}</span><span>{val}</span></div>
        <div class="mini-bar-bg"><div class="mini-bar-fill" style="width:{pct}%;background:{color}"></div></div>"""
    html += "</div>"
    return html

def kv_rows(pairs: list) -> str:
    return "".join(
        f'<div class="kv-row"><span class="kv-key">{k}</span><span class="kv-val">{v}</span></div>'
        for k, v in pairs
    )

def rich_bubble(icon, title, tag, body_html):
    return f"""<div class="rich-bubble">
        <div class="rb-header">
            <span class="rb-icon">{icon}</span>
            <span class="rb-title">{title}</span>
            <span class="rb-tag">{tag}</span>
        </div>
        {body_html}
    </div>"""

def build_context(D: dict) -> str:
    df_d, df_w = D["df_deals"], D["df_work"]
    acc        = D["account"]
    users      = D["users"]
    upd_d      = D["upd_deals"]
    upd_w      = D["upd_work"]
    hooks_d    = D["hooks_deals"]
    hooks_w    = D["hooks_work"]
    workspaces = D["workspaces"]

    def col_summary(df):
        cats = {}
        for c in df.columns:
            if c in ("_id","Item Name","Created At","Updated At"):
                continue
            vc = df[c].value_counts().head(5)
            if len(vc):
                cats[c] = {str(k): int(v) for k, v in vc.items()}
        return cats

    ctx = {
        "account":       acc,
        "workspaces":    [{"name": w.get("name"), "kind": w.get("kind")} for w in workspaces],
        "team_count":    len(users),
        "admins":        [u["name"] for u in users if u.get("is_admin")],
        "deals_board": {
            "name":        D["deals_meta"].get("name"),
            "total_items": len(df_d),
            "groups":      [g["title"] for g in D["deals_groups"]],
            "columns":     [c["title"] for c in D["deals_cols"]],
            "column_breakdowns": col_summary(df_d),
            "recent_updates": [{"item": u["item"], "author": u["author"], "preview": u["body"][:80]} for u in upd_d[:5]],
            "webhooks":    [h.get("event") for h in hooks_d],
        },
        "work_board": {
            "name":        D["work_meta"].get("name"),
            "total_items": len(df_w),
            "groups":      [g["title"] for g in D["work_groups"]],
            "columns":     [c["title"] for c in D["work_cols"]],
            "column_breakdowns": col_summary(df_w),
            "recent_updates": [{"item": u["item"], "author": u["author"], "preview": u["body"][:80]} for u in upd_w[:5]],
            "webhooks":    [h.get("event") for h in hooks_w],
        },
    }
    return json.dumps(ctx, indent=2, default=str)

SYSTEM_PROMPT = """You are an AI assistant embedded in a Monday.com dashboard.
You have full context about the user's boards, items, groups, columns, updates, team and webhooks.

Always respond with a JSON object (no markdown, no backticks) in this exact schema:
{
  "icon": "<single emoji>",
  "title": "<short headline, max 8 words>",
  "tag": "<category: Deals | Work | Team | Account | Chart | Summary>",
  "type": "<one of: kv | bars | text | list>",
  "summary": "<1-2 sentence plain text answer>",
  "kv": [["key","value"], ...],          // for type=kv (up to 8 pairs)
  "bars": [["label", number], ...],      // for type=bars (up to 8 items)
  "list": ["item1", "item2", ...],       // for type=list
  "followups": ["follow-up q 1", "follow-up q 2", "follow-up q 3"]
}

Rules:
- Always fill "summary" regardless of type.
- For counts, rankings, breakdowns → use type=bars.
- For profiles, details → use type=kv.
- For lists of names/items → use type=list.
- For general answers → use type=text (kv/bars/list can be empty).
- Always suggest 3 smart follow-up questions in "followups".
- Be concise and data-driven. Use exact numbers from the context.
"""

def ask_claude(question: str, context: str) -> dict:
    """Call Anthropic API and return parsed JSON response."""
    if not ANTHROPIC_KEY:
        # Fallback rule-based when no key is set
        return fallback_answer(question)

    payload = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 1000,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": f"CONTEXT:\n{context}\n\nQUESTION: {question}"}]
    }
    headers = {
        "x-api-key": ANTHROPIC_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    try:
        r = requests.post(ANT_URL, json=payload, headers=headers, timeout=20)
        raw = r.json()["content"][0]["text"]
        # strip any accidental fences
        raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
        raw = re.sub(r"```$", "", raw.strip())
        return json.loads(raw)
    except Exception as e:
        return {
            "icon": "⚠️", "title": "API Error", "tag": "Error",
            "type": "text", "summary": str(e),
            "kv": [], "bars": [], "list": [],
            "followups": ["Try again?", "Show total deals", "Show team members"],
        }

def fallback_answer(q: str) -> dict:
    """Simple rule-based fallback (used when no Anthropic key)."""
    D  = st.session_state.get("_data", {})
    ql = q.lower()
    df_d = D.get("df_deals", pd.DataFrame())
    df_w = D.get("df_work",  pd.DataFrame())
    users = D.get("users", [])

    if any(x in ql for x in ["deal", "deals"]):
        col_counts = {}
        for c in df_d.columns:
            if c not in ("_id","Item Name","Created At","Updated At","Subscribers","Subitems") and df_d[c].nunique() < 15:
                vc = df_d[c].value_counts().head(6)
                if len(vc):
                    col_counts[c] = list(zip(vc.index.astype(str), vc.values.tolist()))
                    break
        bars = list(col_counts.values())[0] if col_counts else []
        return {
            "icon": "📈", "title": f"Deals Overview ({len(df_d)} items)", "tag": "Deals",
            "type": "bars" if bars else "kv",
            "summary": f"There are {len(df_d)} deals across {len(D.get('deals_groups',[]))} groups.",
            "kv": [["Total deals", len(df_d)], ["Groups", len(D.get('deals_groups',[]))],
                   ["Columns", len(D.get('deals_cols',[]))], ["Updates", len(D.get('upd_deals',[]))]],
            "bars": bars,
            "list": [],
            "followups": ["Show deals by group", "Latest deal updates", "Which deals have subitems?"],
        }
    if any(x in ql for x in ["work", "order"]):
        return {
            "icon": "🛠", "title": f"Work Orders ({len(df_w)} items)", "tag": "Work",
            "type": "kv",
            "summary": f"There are {len(df_w)} work orders across {len(D.get('work_groups',[]))} groups.",
            "kv": [["Total work orders", len(df_w)], ["Groups", len(D.get('work_groups',[]))],
                   ["Columns", len(D.get('work_cols',[]))], ["Updates", len(D.get('upd_work',[]))]],
            "bars": [], "list": [],
            "followups": ["Show work order status breakdown", "Latest work updates", "Work orders by group"],
        }
    if any(x in ql for x in ["user", "team", "member", "people"]):
        admins = [u["name"] for u in users if u.get("is_admin")]
        return {
            "icon": "👥", "title": f"Team — {len(users)} members", "tag": "Team",
            "type": "list",
            "summary": f"Your account has {len(users)} users, {len(admins)} of whom are admins.",
            "kv": [], "bars": [],
            "list": [u["name"] for u in users[:10]],
            "followups": ["Who are the admins?", "Show user emails", "How many guests?"],
        }
    if any(x in ql for x in ["update", "comment", "activity"]):
        all_upd = D.get("upd_deals",[]) + D.get("upd_work",[])
        all_upd.sort(key=lambda x: x["created"], reverse=True)
        return {
            "icon": "💬", "title": "Recent Activity", "tag": "Summary",
            "type": "list",
            "summary": f"Found {len(all_upd)} recent updates across both boards.",
            "kv": [], "bars": [],
            "list": [f"{u['author']} on '{u['item']}': {u['body'][:60]}…" for u in all_upd[:6]],
            "followups": ["Show deal updates only", "Show work order updates", "Who commented most?"],
        }
    return {
        "icon": "🤖", "title": "How can I help?", "tag": "Summary",
        "type": "text",
        "summary": "Try asking about deals, work orders, team members, or recent updates.",
        "kv": [], "bars": [], "list": [],
        "followups": ["Show total deals", "Summarise work orders", "List team members"],
    }

def render_rich_response(resp: dict):
    """Render the AI JSON response as a styled rich bubble + chart."""
    icon    = resp.get("icon", "🤖")
    title   = resp.get("title", "Answer")
    tag     = resp.get("tag", "Info")
    rtype   = resp.get("type", "text")
    summary = resp.get("summary", "")
    kv      = resp.get("kv", [])
    bars    = resp.get("bars", [])
    lst     = resp.get("list", [])

    body = f'<p style="font-size:.85rem;color:rgba(255,255,255,.75);margin-bottom:.6rem">{summary}</p>'

    if rtype == "kv" and kv:
        body += kv_rows([(str(k), str(v)) for k, v in kv])
    elif rtype == "list" and lst:
        body += "".join(f'<div class="kv-row"><span class="kv-val">• {item}</span></div>' for item in lst)
    elif rtype == "bars" and bars:
        s = pd.Series({str(b[0]): b[1] for b in bars})
        body += mini_bars(s)

    st.markdown(rich_bubble(icon, title, tag, body), unsafe_allow_html=True)

    # If bars data — also show native Streamlit chart
    if rtype == "bars" and bars:
        chart_s = pd.Series({str(b[0]): b[1] for b in bars})
        st.bar_chart(chart_s, use_container_width=True, color="#633cff")

    # Follow-ups as clickable chips
    followups = resp.get("followups", [])
    if followups:
        st.markdown("**Suggested follow-ups:**")
        cols = st.columns(len(followups))
        for i, fq in enumerate(followups):
            with cols[i]:
                if st.button(fq, key=f"fu_{id(resp)}_{i}", use_container_width=True):
                    st.session_state["_pending_question"] = fq
                    st.rerun()

st.markdown("""
<div class="dash-header">
  <div class="logo">⚡</div>
  <div>
    <h1>Monday AI Dashboard</h1>
    <div class="subtitle">Live data · AI-powered insights</div>
  </div>
  <div style="margin-left:auto">
    <span class="status-badge"><span class="dot"></span>Live</span>
  </div>
</div>
""", unsafe_allow_html=True)

with st.spinner("Fetching all data from Monday.com…"):
    D = load_all()

# store for fallback chatbot
st.session_state["_data"] = D

df_deals      = D["df_deals"]
df_work       = D["df_work"]
deals_meta    = D["deals_meta"]
work_meta     = D["work_meta"]
deals_groups  = D["deals_groups"]
work_groups   = D["work_groups"]
deals_cols    = D["deals_cols"]
work_cols     = D["work_cols"]
upd_deals     = D["upd_deals"]
upd_work      = D["upd_work"]
users         = D["users"]
tags_deals    = D["tags_deals"]
tags_work     = D["tags_work"]
hooks_deals   = D["hooks_deals"]
hooks_work    = D["hooks_work"]
account       = D["account"]
workspaces    = D["workspaces"]
me            = D["me"]

st.markdown('<div class="section-label">🏢 &nbsp;Account</div>', unsafe_allow_html=True)
c1, c2, c3, c4, c5, c6 = st.columns(6)
summaries = [
    (c1, "Total Deals",       len(df_deals),   f"{len(deals_groups)} groups",  "linear-gradient(90deg,#633cff,#a78bfa)"),
    (c2, "Work Orders",       len(df_work),    f"{len(work_groups)} groups",   "linear-gradient(90deg,#00c896,#00a876)"),
    (c3, "Team Members",      len(users),      "active users",                 "linear-gradient(90deg,#0ea5e9,#6366f1)"),
    (c4, "Deal Columns",      len(deals_cols), "schema fields",                "linear-gradient(90deg,#f59e0b,#f97316)"),
    (c5, "Work Columns",      len(work_cols),  "schema fields",                "linear-gradient(90deg,#ec4899,#a855f7)"),
    (c6, "Workspaces",        len(workspaces), account.get("tier",""),         "linear-gradient(90deg,#10b981,#0ea5e9)"),
]
for col, label, val, sub, accent in summaries:
    with col:
        st.markdown(metric_card(label, val, sub, accent), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Account + me info
if account or me:
    with st.expander("🔍  Account & logged-in user details"):
        lc, rc = st.columns(2)
        with lc:
            st.markdown("**Account**")
            st.markdown(f"""<div class="info-card">
                <div class="ic-title">{account.get('name','—')}</div>
                <div class="ic-meta">
                  Slug: {account.get('slug','—')}&nbsp;&nbsp;·&nbsp;&nbsp;
                  Tier: {account.get('tier','—')}&nbsp;&nbsp;·&nbsp;&nbsp;
                  Max users: {(account.get('plan') or {}).get('max_users','—')}
                </div>
            </div>""", unsafe_allow_html=True)
        with rc:
            st.markdown("**Logged-in user**")
            st.markdown(f"""<div class="info-card">
                <div class="ic-title">{me.get('name','—')}</div>
                <div class="ic-meta">
                  {me.get('email','—')}&nbsp;&nbsp;·&nbsp;&nbsp;
                  {me.get('title','—')}&nbsp;&nbsp;·&nbsp;&nbsp;
                  Admin: {'✅' if me.get('is_admin') else '—'}
                </div>
            </div>""", unsafe_allow_html=True)

        if workspaces:
            st.markdown("**Workspaces**")
            ws_df = pd.DataFrame([{"Name": w.get("name"), "Kind": w.get("kind"), "Description": w.get("description","")} for w in workspaces])
            st.dataframe(ws_df, use_container_width=True, hide_index=True)

def extract_hex(gradient: str) -> str:
    """Pull the first #hex colour out of a CSS gradient string."""
    m = re.search(r"(#[0-9a-fA-F]{6})", gradient)
    return m.group(1) if m else "#633cff"

def render_board_section(label, emoji, df, meta, groups, cols, updates, tags, hooks, color):
    st.markdown(f'<div class="styled-divider"></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-label">{emoji} &nbsp;{label}</div>', unsafe_allow_html=True)
    owner = (meta.get("owner") or {}).get("name", "—")
    ws    = (meta.get("workspace") or {}).get("name", "—")
    st.markdown(
        f'<div class="section-title">{meta.get("name", label)}'
        f' <span style="font-size:.85rem;color:rgba(255,255,255,.3);font-weight:400">· {owner} · {ws}</span></div>',
        unsafe_allow_html=True,
    )

    tabs = st.tabs(["📋 Items", "🗂 Groups & Schema", "💬 Updates", "📊 Charts", "🏷 Tags & Webhooks"])

    with tabs[0]:
        if not df.empty:
            st.markdown(f"**{len(df)} items** — state, group, timestamps, subscribers, subitems")
            disp = [c for c in df.columns if c != "_id"]
            st.dataframe(df[disp], use_container_width=True, height=420)

            # quick inline metrics
            mc1, mc2, mc3 = st.columns(3)
            with mc1:
                active = df[df["State"] == "active"].shape[0] if "State" in df.columns else "—"
                st.markdown(metric_card("Active items", active, "", color), unsafe_allow_html=True)
            with mc2:
                with_sub = df[df["Subitems"] > 0].shape[0] if "Subitems" in df.columns else "—"
                st.markdown(metric_card("Have subitems", with_sub, "", "linear-gradient(90deg,#f59e0b,#f97316)"), unsafe_allow_html=True)
            with mc3:
                w_subs = df[df["Subscribers"] > 0].shape[0] if "Subscribers" in df.columns else "—"
                st.markdown(metric_card("Have subscribers", w_subs, "", "linear-gradient(90deg,#10b981,#0ea5e9)"), unsafe_allow_html=True)
        else:
            st.info("No items found.")

    with tabs[1]:
        cl, cr = st.columns(2)
        with cl:
            st.markdown("**Groups**")
            for g in groups:

                st.markdown(
                    f'<div class="info-card"><div class="ic-title" style="border-left:3px solid {extract_hex(color)};padding-left:.5rem">'
                    f'{g["title"]}</div><div class="ic-meta">id: {g["id"]}</div></div>',
                    unsafe_allow_html=True,
                )
            if not groups:
                st.info("No groups.")
        with cr:
            st.markdown("**Column Schema**")
            if cols:
                st.dataframe(
                    pd.DataFrame([{"Title": c["title"], "Type": c["type"], "ID": c["id"]} for c in cols]),
                    use_container_width=True, hide_index=True,
                )

    with tabs[2]:
        if updates:
            for u in updates[:25]:
                body = u["body"][:220] + ("…" if len(u["body"]) > 220 else "")
                assets_badge = f" · 📎 {u['assets']} file(s)" if u.get("assets") else ""
                st.markdown(
                    f'<div class="update-card" style="border-left-color:{extract_hex(color)}">'
                    f'<div class="uc-author" style="color:#a78bfa">👤 {u["author"]}  ·  📌 {u["item"]}</div>'
                    f'<div class="uc-body">{body or "<em>(no text)</em>"}</div>'
                    f'<div class="uc-time">{fmt_date(u["created"])} · {u["replies"]} replies{assets_badge}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.info("No updates found.")

    with tabs[3]:
        if not df.empty:
            cat = [
                c for c in df.columns
                if c not in ("_id","Item Name","Created At","Updated At","Subscribers","Subitems")
                and 1 < df[c].nunique() < 18
            ]
            if cat:
                sel = st.selectbox("Column to visualise", cat, key=f"chart_{label}")
                vc  = df[sel].value_counts()
                st.bar_chart(vc, use_container_width=True, color=extract_hex(color))
                if "Group" in df.columns and sel != "Group":
                    st.markdown("**Breakdown by Group**")
                    pivot = df.groupby(["Group", sel]).size().unstack(fill_value=0)
                    st.dataframe(pivot, use_container_width=True)
                # Created-at timeline
                if "Created At" in df.columns:
                    df2 = df.copy()
                    df2["_month"] = pd.to_datetime(df2["Created At"], errors="coerce", utc=True).dt.to_period("M").astype(str)
                    timeline = df2["_month"].value_counts().sort_index()
                    if len(timeline) > 1:
                        st.markdown("**Items created per month**")
                        st.line_chart(timeline, use_container_width=True)
            else:
                st.info("No suitable columns to chart.")

    with tabs[4]:
        tl, tr = st.columns(2)
        with tl:
            st.markdown("**Tags**")
            if tags:
                for t in tags:
                    st.markdown(f'<span class="group-pill">🏷 {t["name"]}</span>', unsafe_allow_html=True)
            else:
                st.info("No tags.")
        with tr:
            st.markdown("**Webhooks**")
            if hooks:
                for h in hooks:
                    st.markdown(
                        f'<div class="info-card"><div class="ic-title">🔔 {h.get("event","unknown")}</div>'
                        f'<div class="ic-meta">id: {h.get("id")} · board: {h.get("board_id")}</div></div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No webhooks configured.")


render_board_section(
    "Deals Board", "📈",
    df_deals, deals_meta, deals_groups, deals_cols, upd_deals, tags_deals, hooks_deals,
    "linear-gradient(90deg,#633cff,#a78bfa)",
)

render_board_section(
    "Work Orders Board", "🛠",
    df_work, work_meta, work_groups, work_cols, upd_work, tags_work, hooks_work,
    "linear-gradient(90deg,#00c896,#00a876)",
)

st.markdown('<div class="styled-divider"></div>', unsafe_allow_html=True)
st.markdown('<div class="section-label">👥 &nbsp;Team</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Account Members</div>', unsafe_allow_html=True)

if users:
    admins   = [u for u in users if u.get("is_admin")]
    guests   = [u for u in users if u.get("is_guest")]
    regulars = [u for u in users if not u.get("is_admin") and not u.get("is_guest")]
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown(metric_card("Admins",  len(admins),   "full access",    "linear-gradient(90deg,#ef4444,#f97316)"), unsafe_allow_html=True)
    with c2: st.markdown(metric_card("Members", len(regulars), "standard users", "linear-gradient(90deg,#633cff,#a78bfa)"), unsafe_allow_html=True)
    with c3: st.markdown(metric_card("Guests",  len(guests),   "limited access", "linear-gradient(90deg,#0ea5e9,#6366f1)"), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander(f"View all {len(users)} users"):
        st.dataframe(pd.DataFrame([{
            "Name":   u["name"],
            "Email":  u.get("email",""),
            "Title":  u.get("title","—"),
            "Admin":  "✅" if u.get("is_admin") else "—",
            "Guest":  "✅" if u.get("is_guest") else "—",
            "Teams":  ", ".join(t["name"] for t in u.get("teams",[])) or "—",
            "Joined": fmt_date(u.get("created_at","")),
        } for u in users]), use_container_width=True, hide_index=True)

st.markdown('<div class="styled-divider"></div>', unsafe_allow_html=True)
st.markdown('<div class="section-label">📡 &nbsp;Activity Feed</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Latest Updates — Both Boards</div>', unsafe_allow_html=True)

all_upd = [(u, "deals") for u in upd_deals] + [(u, "work") for u in upd_work]
all_upd.sort(key=lambda x: x[0]["created"], reverse=True)
for u, board in all_upd[:18]:
    bc    = "#633cff" if board == "deals" else "#00c896"
    btag  = "Deals" if board == "deals" else "Work"
    body  = u["body"][:180] + ("…" if len(u["body"]) > 180 else "")
    st.markdown(
        f'<div class="update-card" style="border-left-color:{bc}">'
        f'<div class="uc-author" style="color:{bc}">[{btag}] 👤 {u["author"]}  ·  📌 {u["item"]}</div>'
        f'<div class="uc-body">{body or "<em>(no text)</em>"}</div>'
        f'<div class="uc-time">{fmt_date(u["created"])} · {u["replies"]} replies</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="styled-divider"></div>', unsafe_allow_html=True)
st.markdown('<div class="section-label">💬 &nbsp;AI Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Ask anything about your Monday data</div>', unsafe_allow_html=True)

# Suggestion chips
SUGGESTIONS = [
    "📊 Summarise deals board",
    "🛠 Work order breakdown",
    "👥 List team members",
    "💬 Show recent updates",
    "📅 Items created this month",
    "🔔 Any webhooks configured?",
]
st.markdown('<div class="chip-row">' +
    "".join(f'<span class="chip" onclick="">{s}</span>' for s in SUGGESTIONS) +
'</div>', unsafe_allow_html=True)

# Handle follow-up chip clicks
if "_pending_question" in st.session_state:
    pending = st.session_state.pop("_pending_question")
else:
    pending = None

st.markdown('<div class="chat-outer">', unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Replay history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and isinstance(msg.get("data"), dict):
            render_rich_response(msg["data"])
        else:
            st.markdown(msg["content"])

# Process pending follow-up OR new input
prompt = pending or st.chat_input("Ask about deals, work orders, team, updates, charts…")

if prompt:
    # User bubble
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Assistant bubble
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            context  = build_context(D)
            response = ask_claude(prompt, context)
        render_rich_response(response)

    st.session_state.messages.append({"role": "assistant", "content": response.get("summary",""), "data": response})

st.markdown('</div>', unsafe_allow_html=True)