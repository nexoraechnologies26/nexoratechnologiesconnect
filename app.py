"""Nexora Technologies - Flask backend (run with: py app.py)"""
import os, json, sqlite3, secrets, urllib.request
from functools import wraps
from flask import (Flask, send_from_directory, request, jsonify, session,
                   redirect, url_for, render_template_string, Response)
from werkzeug.security import generate_password_hash, check_password_hash

ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, 'nexora.db')
app = Flask(__name__, static_folder=None)
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')
ADMIN_USER = os.environ.get('ADMIN_USER', 'admin')
ADMIN_HASH = generate_password_hash(os.environ.get('ADMIN_PASSWORD', 'Nexora@2026'))
SITE = 'http://127.0.0.1:5000'

def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c

def init_db():
    c = db()
    c.executescript('''
    CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, title TEXT, category TEXT, description TEXT, tech TEXT, link TEXT, status TEXT DEFAULT 'Live', created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS contacts(id INTEGER PRIMARY KEY, name TEXT, contact TEXT, service TEXT, message TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT, service TEXT, date TEXT, time TEXT, details TEXT, status TEXT DEFAULT 'Pending', created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS newsletter(id INTEGER PRIMARY KEY, email TEXT UNIQUE, created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY, name TEXT, rating INTEGER, text TEXT, approved INTEGER DEFAULT 0, created TEXT DEFAULT CURRENT_TIMESTAMP);
    ''')
    if not c.execute('SELECT 1 FROM projects').fetchone():
        seed = [
         ('Smart Business Dashboard','Web','Analytics dashboard with live charts, roles and exports.','Python, Flask, SQL, JavaScript','#projects','Live'),
         ('Retail Mobile App','Mobile','Android & iOS shopping app with payments and offers.','Flutter, Firebase, API','#projects','Live'),
         ('AI Support Assistant','AI','Chatbot that answers customer questions 24/7.','Python, Gemini API, Flask','#ai','Live'),
         ('Cloud Inventory System','Cloud','Multi-branch stock management hosted on the cloud.','Cloud, SQL, Python','#projects','In Progress')]
        c.executemany('INSERT INTO projects(title,category,description,tech,link,status) VALUES(?,?,?,?,?,?)', seed)
    if not c.execute('SELECT 1 FROM reviews').fetchone():
        c.executemany('INSERT INTO reviews(name,rating,text,approved) VALUES(?,?,?,1)', [
         ('Arun K., Retail Owner',5,'Nexora turned our idea into a working app in weeks. Clear communication and a beautiful result.'),
         ('Divya S., Startup Founder',5,'The AI assistant they built reduced our support load a lot. Highly recommended.'),
         ('Meenakshi R., Clinic Manager',5,'Professional team, great design and quick support after launch.')])
    c.commit(); c.close()

def clean(v, n=500): return str(v or '').strip()[:n]

@app.after_request
def headers(r):
    r.headers['X-Content-Type-Options'] = 'nosniff'
    r.headers['X-Frame-Options'] = 'SAMEORIGIN'
    r.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    return r

# ---------------- pages ----------------
@app.route('/')
def home(): return send_from_directory(ROOT, 'index.html')

@app.route('/privacy')
def privacy(): return send_from_directory(ROOT, 'privacy.html')

@app.route('/terms')
def terms(): return send_from_directory(ROOT, 'terms.html')

@app.route('/robots.txt')
def robots(): return Response('User-agent: *\nAllow: /\nDisallow: /admin\nSitemap: /sitemap.xml\n', mimetype='text/plain')

@app.route('/sitemap.xml')
def sitemap():
    urls = ['/', '/privacy', '/terms']
    body = ''.join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls)
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>', mimetype='application/xml')

# ---------------- public API ----------------
@app.route('/api/projects')
def api_projects():
    c = db(); rows = [dict(r) for r in c.execute('SELECT * FROM projects ORDER BY id DESC')]; c.close()
    return jsonify(rows)

@app.route('/api/reviews', methods=['GET', 'POST'])
def api_reviews():
    c = db()
    if request.method == 'POST':
        d = request.get_json(silent=True) or {}
        name, text = clean(d.get('name'), 60), clean(d.get('text'), 400)
        try: rating = max(1, min(5, int(d.get('rating', 5))))
        except (TypeError, ValueError): rating = 5
        if len(name) < 2 or len(text) < 10:
            c.close(); return jsonify({'ok': False, 'error': 'Please enter your name and a short review.'}), 400
        c.execute('INSERT INTO reviews(name,rating,text) VALUES(?,?,?)', (name, rating, text)); c.commit(); c.close()
        return jsonify({'ok': True, 'message': 'Thank you! Your review will appear after approval.'})
    rows = [dict(r) for r in c.execute('SELECT name,rating,text FROM reviews WHERE approved=1 ORDER BY id DESC LIMIT 12')]; c.close()
    return jsonify(rows)

@app.route('/api/contact', methods=['POST'])
def api_contact():
    d = request.get_json(silent=True) or {}
    name, contact, msg = clean(d.get('name'), 80), clean(d.get('contact'), 120), clean(d.get('message'), 2000)
    if len(name) < 2 or len(contact) < 5 or len(msg) < 5:
        return jsonify({'ok': False, 'error': 'Please fill name, contact and message.'}), 400
    c = db(); c.execute('INSERT INTO contacts(name,contact,service,message) VALUES(?,?,?,?)', (name, contact, clean(d.get('service'), 80), msg)); c.commit(); c.close()
    return jsonify({'ok': True})

@app.route('/api/booking', methods=['POST'])
def api_booking():
    d = request.get_json(silent=True) or {}
    name, phone = clean(d.get('name'), 80), clean(d.get('phone'), 20)
    if len(name) < 2 or len(phone) < 7:
        return jsonify({'ok': False, 'error': 'Name and a valid phone number are required.'}), 400
    c = db(); c.execute('INSERT INTO bookings(name,email,phone,service,date,time,details) VALUES(?,?,?,?,?,?,?)',
        (name, clean(d.get('email'), 120), phone, clean(d.get('service'), 80), clean(d.get('date'), 20), clean(d.get('time'), 20), clean(d.get('details'), 1000)))
    c.commit(); c.close()
    return jsonify({'ok': True})

@app.route('/api/newsletter', methods=['POST'])
def api_newsletter():
    email = clean((request.get_json(silent=True) or {}).get('email'), 120).lower()
    if '@' not in email or '.' not in email.split('@')[-1]:
        return jsonify({'ok': False, 'error': 'Enter a valid email.'}), 400
    c = db(); c.execute('INSERT OR IGNORE INTO newsletter(email) VALUES(?)', (email,)); c.commit(); c.close()
    return jsonify({'ok': True})

# ---------------- AI ----------------
SYSTEM = ('You are Nexora AI, the assistant of Nexora Technologies (Sivaganga, Tamil Nadu, India). '
          'Help with website ideas, app ideas, business ideas, coding, project planning, requirements and technology suggestions. '
          'Be clear and practical, use short headings and steps. If the user writes in Tamil or Tanglish, reply in the same style. '
          'Never claim to have performed actions you did not perform.')

def gemini(prompt_msgs, system=SYSTEM):
    key = os.environ.get('GEMINI_API_KEY', '').strip()
    if not key: return None
    payload = json.dumps({'systemInstruction': {'parts': [{'text': system}]}, 'contents': prompt_msgs}).encode()
    req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent',
        data=payload, headers={'Content-Type': 'application/json', 'x-goog-api-key': key}, method='POST')
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.loads(r.read().decode())
    parts = res.get('candidates', [{}])[0].get('content', {}).get('parts', [])
    return ''.join(p.get('text', '') for p in parts).strip() or None

def local_reply(m):
    return ('**Here is a starter plan**\n\n1. **Goal** - define who the users are and the main problem.\n'
            '2. **Core features** - login, dashboard, data entry/search, notifications, settings.\n'
            '3. **Design** - mobile-first, clear navigation, accessible colours.\n'
            '4. **Technology** - Flask + SQLite + HTML/CSS/JavaScript is a great small-project stack.\n'
            '5. **Next step** - write the requirements list, then build and test feature by feature.\n\n'
            f'Your message: "{m[:300]}"\n\n_Offline mode: set GEMINI_API_KEY to get live AI answers._')

@app.route('/api/chat', methods=['POST'])
def chat():
    d = request.get_json(silent=True) or {}
    message = clean(d.get('message'), 4000)
    if not message: return jsonify({'reply': 'Please type a message first.'}), 400
    contents = []
    for it in (d.get('history') or [])[-8:]:
        t = clean(it.get('text'), 4000)
        if t: contents.append({'role': 'user' if it.get('role') == 'user' else 'model', 'parts': [{'text': t}]})
    contents.append({'role': 'user', 'parts': [{'text': message}]})
    try:
        ans = gemini(contents)
        if ans: return jsonify({'reply': ans, 'mode': 'ai'})
    except Exception:
        return jsonify({'reply': local_reply(message) + '\n\n_(Live AI is unreachable right now - check key/network.)_', 'mode': 'offline'})
    return jsonify({'reply': local_reply(message), 'mode': 'offline'})

IDEA_KINDS = {'website': 'website idea', 'app': 'mobile app idea', 'startup': 'startup idea', 'business': 'business idea',
              'project': 'final-year / portfolio project idea', 'prompt': 'high-quality AI prompt'}

@app.route('/api/idea', methods=['POST'])
def idea():
    d = request.get_json(silent=True) or {}
    kind, topic = d.get('kind', 'website'), clean(d.get('topic'), 200) or 'any interesting field'
    if kind not in IDEA_KINDS: kind = 'website'
    ask = f'Generate one creative {IDEA_KINDS[kind]} about: {topic}. Give: name, one-line pitch, 5 key features, suggested tech, first 3 steps. Keep it under 200 words.'
    try:
        ans = gemini([{'role': 'user', 'parts': [{'text': ask}]}])
        if ans: return jsonify({'idea': ans, 'mode': 'ai'})
    except Exception: pass
    return jsonify({'idea': f'**{topic.title()} - {IDEA_KINDS[kind].title()}**\n\n- Pitch: a simple, modern solution for {topic}.\n- Features: user login, dashboard, smart search, notifications, admin panel.\n- Tech: Flask, SQLite, JavaScript.\n- Steps: 1) list users and problems, 2) design screens, 3) build MVP and test.\n\n_Add GEMINI_API_KEY for fully unique AI ideas._', 'mode': 'offline'})

# ---------------- admin ----------------
def login_required(f):
    @wraps(f)
    def w(*a, **k):
        if not session.get('admin'): return redirect(url_for('admin_login'))
        return f(*a, **k)
    return w

ADMIN_CSS = '''<style>body{font-family:Segoe UI,Arial;background:#FFFDF5;color:#32111C;margin:0;padding:24px}h1,h2{color:#4A1828}
.card{background:#fff;border:1px solid #E8CFC5;border-radius:14px;padding:18px;margin:16px 0;overflow:auto}input,select,textarea{padding:10px;border:1px solid #D8A1A8;border-radius:8px;margin:4px 0;width:100%;box-sizing:border-box}
button,.btn{background:#4A1828;color:#fff;border:0;padding:9px 16px;border-radius:999px;cursor:pointer;text-decoration:none;display:inline-block}
table{border-collapse:collapse;width:100%;font-size:14px}td,th{border-bottom:1px solid #E8CFC5;padding:8px;text-align:left;vertical-align:top}.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}a{color:#B76E79}</style>'''

LOGIN = ADMIN_CSS + '''<div class="card" style="max-width:380px;margin:12vh auto"><h1>Nexora Admin</h1><p style="color:#b00">{{err}}</p>
<form method="post"><input name="u" placeholder="Username" autocomplete="username"><input name="p" type="password" placeholder="Password" autocomplete="current-password"><br><br><button>Login</button> <a href="/">Back to site</a></form></div>'''

PANEL = ADMIN_CSS + '''<h1>Nexora Admin Dashboard</h1><a class="btn" href="/">View site</a> <a class="btn" href="/admin/logout">Logout</a>
<div class="card"><h2>Add project (link placement)</h2><form method="post" action="/admin/project"><div class="row">
<input name="title" placeholder="Project title" required><select name="category"><option>Web</option><option>Mobile</option><option>AI</option><option>Cloud</option></select>
<input name="link" placeholder="Project link (https://...)"><input name="tech" placeholder="Technologies: Python, Flask"><select name="status"><option>Live</option><option>In Progress</option><option>Completed</option></select></div>
<textarea name="description" placeholder="Short description" rows="2"></textarea><button>Add project</button></form></div>
<div class="card"><h2>Projects</h2><table><tr><th>Title</th><th>Category</th><th>Link</th><th>Status</th><th></th></tr>
{% for p in projects %}<tr><td>{{p.title}}</td><td>{{p.category}}</td><td><a href="{{p.link}}" target="_blank" rel="noopener">{{p.link}}</a></td><td>{{p.status}}</td>
<td><form method="post" action="/admin/delete/projects/{{p.id}}"><button>Delete</button></form></td></tr>{% endfor %}</table></div>
<div class="card"><h2>Consultation bookings</h2><table><tr><th>Name</th><th>Phone</th><th>Service</th><th>Date/Time</th><th>Details</th><th>Status</th></tr>
{% for b in bookings %}<tr><td>{{b.name}}<br>{{b.email}}</td><td>{{b.phone}}</td><td>{{b.service}}</td><td>{{b.date}} {{b.time}}</td><td>{{b.details}}</td>
<td><form method="post" action="/admin/booking/{{b.id}}"><select name="status" onchange="this.form.submit()">{% for s in ['Pending','Confirmed','Completed','Cancelled'] %}<option {{'selected' if s==b.status}}>{{s}}</option>{% endfor %}</select></form></td></tr>{% endfor %}</table></div>
<div class="card"><h2>Contact messages</h2><table><tr><th>Name</th><th>Contact</th><th>Service</th><th>Message</th><th>Date</th></tr>
{% for m in contacts %}<tr><td>{{m.name}}</td><td>{{m.contact}}</td><td>{{m.service}}</td><td>{{m.message}}</td><td>{{m.created}}</td></tr>{% endfor %}</table></div>
<div class="card"><h2>Reviews (approve to publish)</h2><table>{% for r in reviews %}<tr><td>{{r.name}} ({{r.rating}}/5)</td><td>{{r.text}}</td><td>{{'Approved' if r.approved else 'Pending'}}</td>
<td><form method="post" action="/admin/review/{{r.id}}"><button>{{'Hide' if r.approved else 'Approve'}}</button></form></td></tr>{% endfor %}</table></div>
<div class="card"><h2>Newsletter subscribers ({{news|length}})</h2><p>{% for n in news %}{{n.email}}, {% endfor %}</p></div>'''

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    err = ''
    if request.method == 'POST':
        if request.form.get('u') == ADMIN_USER and check_password_hash(ADMIN_HASH, request.form.get('p', '')):
            session['admin'] = True; return redirect(url_for('admin'))
        err = 'Invalid username or password.'
    return render_template_string(LOGIN, err=err)

@app.route('/admin/logout')
def admin_logout(): session.clear(); return redirect('/')

@app.route('/admin')
@login_required
def admin():
    c = db(); q = lambda s: [dict(r) for r in c.execute(s)]
    html = render_template_string(PANEL, projects=q('SELECT * FROM projects ORDER BY id DESC'), bookings=q('SELECT * FROM bookings ORDER BY id DESC'),
        contacts=q('SELECT * FROM contacts ORDER BY id DESC LIMIT 100'), reviews=q('SELECT * FROM reviews ORDER BY id DESC'), news=q('SELECT * FROM newsletter'))
    c.close(); return html

@app.route('/admin/project', methods=['POST'])
@login_required
def admin_project():
    f = request.form; link = clean(f.get('link'), 300)
    if link and not link.startswith(('http://', 'https://', '#', '/')): link = 'https://' + link
    c = db(); c.execute('INSERT INTO projects(title,category,description,tech,link,status) VALUES(?,?,?,?,?,?)',
        (clean(f.get('title'), 100), clean(f.get('category'), 20), clean(f.get('description'), 400), clean(f.get('tech'), 150), link, clean(f.get('status'), 20)))
    c.commit(); c.close(); return redirect(url_for('admin'))

@app.route('/admin/delete/projects/<int:i>', methods=['POST'])
@login_required
def admin_delete(i):
    c = db(); c.execute('DELETE FROM projects WHERE id=?', (i,)); c.commit(); c.close(); return redirect(url_for('admin'))

@app.route('/admin/booking/<int:i>', methods=['POST'])
@login_required
def admin_booking(i):
    s = request.form.get('status', 'Pending')
    if s in ('Pending', 'Confirmed', 'Completed', 'Cancelled'):
        c = db(); c.execute('UPDATE bookings SET status=? WHERE id=?', (s, i)); c.commit(); c.close()
    return redirect(url_for('admin'))

@app.route('/admin/review/<int:i>', methods=['POST'])
@login_required
def admin_review(i):
    c = db(); c.execute('UPDATE reviews SET approved=1-approved WHERE id=?', (i,)); c.commit(); c.close(); return redirect(url_for('admin'))

# ---------------- static + 404 ----------------
BLOCK = {'app.py', 'nexora.db', 'requirements.txt', 'RUN_WEBSITE.bat', 'README.txt'}
@app.route('/<path:path>')
def static_files(path):
    ASSETS = ('style.css', 'main.js', 'logo.png', 'slide1.jpg', 'slide2.jpg', 'slide3.jpg', 'slide4.jpg', 'slide5.jpg', 'favicon.ico')
    if path in BLOCK or path.startswith('__pycache__') or path not in ASSETS:
        return send_from_directory(ROOT, '404.html'), 404
    return send_from_directory(ROOT, path)

@app.errorhandler(404)
def nf(e): return send_from_directory(ROOT, '404.html'), 404

init_db()
if __name__ == '__main__':
    print('Nexora Technologies running at http://127.0.0.1:5000')
    print('Admin panel: http://127.0.0.1:5000/admin  (user: admin / password: Nexora@2026 - change via ADMIN_PASSWORD)')
    app.run(host='127.0.0.1', port=5000, debug=False)
