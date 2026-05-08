from flask import Flask, render_template, render_template_string, request, redirect, url_for, session, flash
import sqlite3
import hashlib
import os
import secrets
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', os.urandom(32))
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=False 
)

DATABASE = 'blog.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS blogs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            author_id INTEGER NOT NULL,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (author_id) REFERENCES users(id)
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        admin_password = generate_password_hash('admin_password_very_very_secret_2026')
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                       ('admin', admin_password, 'writer'))
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                       ('guest', generate_password_hash('guest'), 'reader'))
        
        admin_id = cursor.lastrowid
        
        blogs = [
        ("APT28 (Fancy Bear): A Decade of Cyber Espionage", 
         """
### Overview
APT28, widely known as **Fancy Bear** (also tracked as Pawn Storm, Sofacy Group, Sednit, and STRONTIUM), is one of the most notorious cyber espionage groups in history. Attributed to the Russian military intelligence agency GRU (specifically Unit 26165 and Unit 74455), they have been active since at least the mid-2000s. Their primary mission is to collect intelligence on defense and geopolitical issues, often targeting government, military, and security organizations.

### Key Operations
Fancy Bear gained global infamy during the 2016 US Presidential Election. They were responsible for the breach of the Democratic National Committee (DNC) and the subsequent leak of emails, an operation designed to influence the election outcome. Beyond this, they have targeted:
*   **WADA (World Anti-Doping Agency):** After the Russian doping scandal, APT28 compromised WADA's databases and leaked confidential medical records of Western athletes.
*   **NATO:** Persistent targeting of NATO member states and the OSCE to gather strategic intelligence.
*   **Ukraine:** Numerous cyberattacks against Ukrainian military assets and critical infrastructure.

### Tactics, Techniques, and Procedures (TTPs)
APT28 is known for its sophisticated toolset and adaptability.
1.  **Spear-Phishing:** Their primary entry vector. They craft highly convincing emails, often mimicking legitimate services (like Google or Yahoo security alerts) or internal organizational communications.
2.  **Zero-Day Exploits:** They frequently leverage zero-day vulnerabilities in common software such as Adobe Flash, Java, and Microsoft Windows to gain initial access.
3.  **Malware Arsenal:**
    *   **X-Agent (CHOPSTICK):** A modular remote access trojan (RAT) compatible with Windows, Linux, iOS, and Android. It allows for keylogging, screen capture, and file exfiltration.
    *   **X-Tunnel:** A network tunneling tool used to maintain persistent access and exfiltrate data through firewalls.
    *   **Zebrocy:** A malware family often used in the initial stages of infection.

### Conclusion
APT28 remains a top-tier threat actor. Their alignment with Russian state interests means their targets often mirror the geopolitical tensions of the day. Organizations in defense, government, and media sectors must remain vigilant against their evolving tactics.
         """,
         "images/apt28.jpg"),
        ("APT29 (Cozy Bear): The Stealthy Dukes", 
         """
### Overview
APT29, often referred to as **Cozy Bear** (also known as The Dukes, Yttrium, and NOBELIUM), is a Russian state-sponsored hacking group directed by the Russian Foreign Intelligence Service (SVR). Unlike their counterparts in APT28, who are known for aggressive and sometimes noisy operations, APT29 is characterized by stealth, patience, and a focus on long-term intelligence gathering.

### The SolarWinds Compromise
In 2020, the cybersecurity world was shaken by the discovery of the SolarWinds supply chain attack, a masterclass in stealthy infiltration attributed to APT29.
*   **Method:** They compromised the build system of SolarWinds Orion, a widely used network management software.
*   **Payload:** They injected a backdoor (SUNBURST) into a legitimate software update.
*   **Impact:** Approximately 18,000 customers installed the malicious update, giving APT29 potential access to numerous US government agencies (including the Treasury, Commerce, and Justice Departments) and Fortune 500 companies.
*   **Stealth:** The malware remained dormant for weeks before activating, mimicking legitimate network traffic to blend in.

### Toolset and Methodology
APT29 employs a diverse and constantly changing arsenal to evade detection.
*   **The Duke Family:** A suite of malware tools (MiniDuke, CosmicDuke, OnionDuke) used for various stages of the attack lifecycle.
*   **Cloud Exploitation:** In recent years, they have shifted focus to compromising cloud assets, targeting Microsoft 365 environments and abusing federated authentication to move laterally.
*   **WellMess and WellMail:** Custom malware used in attacks targeting COVID-19 vaccine research organizations in 2020.

### Assessment
APT29 represents the "quiet professional" of cyber espionage. Their ability to remain undetected for months or even years while extracting high-value intelligence makes them one of the most dangerous threat actors operating today.
         """,
         "images/apt29.png"),
        ("Lazarus Group: The Financial Warfare Wing", 
         """
### Overview
The **Lazarus Group** (also known as Hidden Cobra and Guardians of Peace) is a cybercrime and espionage umbrella organization linked to the North Korean government (RGB). What sets Lazarus apart from other state-sponsored groups is their unique dual mission: conducting espionage to support the regime's strategic goals *and* committing large-scale financial theft to fund the state's weapons programs.

### Major Incidents
Lazarus has been behind some of the most destructive and lucrative cyberattacks in history.
1.  **Sony Pictures Hack (2014):** In retaliation for the movie *The Interview*, Lazarus infiltrated Sony Pictures, wiped data, leaked unreleased films and embarrassing emails, and threatened physical violence.
2.  **Bangladesh Bank Heist (2016):** They attempted to steal $1 billion from the Federal Reserve Bank of New York account belonging to the Bangladesh Bank. While a typo prevented the full theft, they successfully stole $81 million.
3.  **WannaCry Ransomware (2017):** Lazarus unleashed the WannaCry cryptoworm, which leveraged the EternalBlue exploit. It spread globally, infecting over 200,000 computers in 150 countries and causing billions of dollars in damages, including crippling parts of the UK's NHS.

### Technical Capabilities
Lazarus demonstrates a mix of sophisticated engineering and reckless brute force.
*   **Cryptocurrency Theft:** They aggressively target crypto exchanges and DeFi platforms, stealing billions in assets using "Trojanized" trading applications (e.g., AppleJeus).
*   **Manuscrypt:** A complex malware family used for espionage against defense, nuclear, and financial industries.
*   **Social Engineering:** They create elaborate fake personas (recruiters, developers) on platforms like LinkedIn to lure victims into downloading malicious files.

### Summary
The Lazarus Group acts as a chaotic and destructive force. Their willingness to cause widespread collateral damage (as seen with WannaCry) and their relentless pursuit of funds make them a threat not just to governments, but to financial institutions and businesses worldwide.
         """,
         "images/lazarus.jpg"),
    ]    
        for title, content, image_url in blogs:
            cursor.execute("INSERT INTO blogs (title, content, author_id, image_url) VALUES (?, ?, ?, ?)", 
                           (title, content, admin_id, image_url))
    
    conn.commit()
    conn.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def writer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'error')
            return redirect(url_for('login'))
        if session.get('role') != 'writer':
            flash('Only writers can access this page', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def generate_csrf_token():
    if '_csrf_token' not in session:
        session['_csrf_token'] = secrets.token_hex(32)
    return session['_csrf_token']

app.jinja_env.globals['csrf_token'] = generate_csrf_token

def verify_csrf_token():
    token = request.form.get('csrf_token')
    if not token or token != session.get('_csrf_token'):
        flash('CSRF token missing or incorrect.', 'error')
        return False
    return True

@app.route('/')
def index():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT blogs.*, users.username 
        FROM blogs 
        JOIN users ON blogs.author_id = users.id 
        ORDER BY blogs.created_at DESC
    ''')
    blogs = cursor.fetchall()
    
    conn.close()
    return render_template('index.html', blogs=blogs)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'reader')
        
        if not username or not password:
            flash('Username and password are required', 'error')
            return redirect(url_for('register'))
        
        if len(username) < 3 or len(username) > 100:
            flash('Username must be between 3 and 100 characters', 'error')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters', 'error')
            return redirect(url_for('register'))
        
        if role not in ['reader', 'writer']:
            role = 'reader'
        
        if not verify_csrf_token():
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password)
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                           (username, hashed_password, role))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists', 'error')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Username and password are required', 'error')
            return redirect(url_for('login'))
        
        if not verify_csrf_token():
            return redirect(url_for('login'))
            
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome back, {username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'success')
    return redirect(url_for('index'))

BLACKLIST = [
    'init','globals','builtins','import','os','popen','read','request','application','TemplateReference',
    'cycler','joiner','namespace','lipsum','getitem','config','for','eval','flashed','range','class','mro',
    'subclasses','pyfile','shell','stdout','base','if','module','RUNCMD','format','args','values','form',
    'cookies','headers','pragma','mimetype','origin','referrer','pop','attr','chr','free','palestine','with'
]

BLACKLIST += ["'",'"',"`",'\\','_','[',']','#']

@app.route('/search')
def search():
    query = request.args.get('q', '')
    
    if not query:
        return redirect(url_for('index'))
        
    query_lower = query.lower()
    for item in BLACKLIST:
        if item in query_lower:
            return "Invalid input detected!", 403
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT blogs.*, users.username 
        FROM blogs 
        JOIN users ON blogs.author_id = users.id 
        WHERE blogs.title LIKE ? OR blogs.content LIKE ?
        ORDER BY blogs.created_at DESC
    ''', (f'%{query}%', f'%{query}%'))
    
    blogs = cursor.fetchall()
    conn.close()
    
    with open('templates/search.html', 'r') as f:
        template_source = f.read()
    
    vulnerable_template = template_source.replace('{{ query }}', query)
    
    return render_template_string(vulnerable_template, blogs=blogs, query=query)

@app.route('/my_blogs')
def my_blogs():
    if 'user_id' not in session:
         return redirect(url_for('index'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT blogs.*, users.username 
        FROM blogs 
        JOIN users ON blogs.author_id = users.id
        WHERE blogs.author_id = ?
        ORDER BY blogs.created_at DESC
    ''', (session['user_id'],))
    blogs = cursor.fetchall()
    conn.close()
    
    return render_template('my_blogs.html', blogs=blogs)

@app.route('/blog/<int:blog_id>')
def view_blog(blog_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT blogs.*, users.username 
        FROM blogs 
        JOIN users ON blogs.author_id = users.id 
        WHERE blogs.id = ?
    ''', (blog_id,))
    blog = cursor.fetchone()
    conn.close()
    
    if not blog:
        flash('Blog not found', 'error')
        return redirect(url_for('index'))
    
    
    return render_template('view_blog.html', blog=blog)

if __name__ == '__main__':
    if not os.path.exists(DATABASE):
        init_db()
    app.run(debug=False, host='0.0.0.0', port=5000)
