import base64
import json
import hmac
import hashlib
from lxml import etree
import sqlite3
import random
import string
import os
import urllib.request
import csv

from flask import Flask, request, render_template, redirect, url_for, make_response, flash

class OOBResolver(etree.Resolver):
    def resolve(self, url, pubid, context):
        if url.startswith('http://') or url.startswith('https://'):
            try:
                import urllib.parse
                import re
                
                req = urllib.request.Request(url, headers={'User-Agent': 'Pokemon'})
                resp = urllib.request.urlopen(req, timeout=3).read()
                dtd_content = resp.decode('utf-8', errors='ignore')
                
                local_entities = {}
                for match in re.finditer(r'<!ENTITY\s+%\s+(\w+)\s+SYSTEM\s+[\'"]file://([^\'"]+)[\'"]>', dtd_content):
                    entity_name = match.group(1)
                    file_path = match.group(2)
                    try:
                        with open(file_path, 'r') as f:
                            local_entities[entity_name] = urllib.parse.quote(f.read())
                    except Exception:
                        pass
                
                sub_urls = re.findall(r'SYSTEM\s+[\'"](https?://[^\'"]+)[\'"]', dtd_content)
                for sub_url in sub_urls:
                    final_url = sub_url
                    for ent_name, ent_val in local_entities.items():
                        final_url = final_url.replace(f'%{ent_name};', ent_val)
                    
                    if final_url != sub_url:
                        try:
                            urllib.request.urlopen(final_url, timeout=3)
                        except Exception:
                            pass

                return self.resolve_string(dtd_content, context)
            except Exception:
                pass
        return super().resolve(url, pubid, context)

app = Flask(__name__)
app.secret_key = 'super_secret_pokemon_key_123'
SECRET_KEY = "secret123"

def get_db_connection():
    conn = sqlite3.connect('pokemon.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, password TEXT, role TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS default_cards (id INTEGER PRIMARY KEY, name TEXT, type TEXT, attack INTEGER, description TEXT, ratio REAL)')
    conn.execute('CREATE TABLE IF NOT EXISTS user_cards (id INTEGER PRIMARY KEY, owner TEXT, name TEXT, type TEXT, attack INTEGER, description TEXT, ratio REAL)')
    
    cur = conn.cursor()
    cur.execute('SELECT COUNT(*) FROM users')
    if cur.fetchone()[0] == 0:
        # conn.execute('INSERT INTO users (name, password, role) VALUES (?, ?, ?)', ('admin', ''.join(random.choices(string.ascii_letters, k=20)), 'admin'))
        conn.execute('INSERT INTO users (name, password, role) VALUES (?, ?, ?)', ('admin', 'pokemon_challenge_admin_with_strong_password123_admin_can_do_anything', 'admin'))
        
        cards = [
            ('Bulbasaur', 'Grass/Poison', 49, 'A strange seed was planted on its back at birth.', 0.7),
            ('Charmander', 'Fire', 52, 'Obviously prefers hot places. When it rains, steam is said to spout from the tip of its tail.', 0.65),
            ('Squirtle', 'Water', 48, 'After birth, its back swells and hardens into a shell.', 0.63),
            ('Pikachu', 'Electric', 55, 'When several of these Pokémon gather, their electricity could build and cause lightning storms.', 0.6),
            ('Jigglypuff', 'Normal/Fairy', 45, 'When its huge eyes light up, it sings a mysteriously soothing melody.', 0.4),
            ('Gengar', 'Ghost/Poison', 65, 'Under a full moon, this Pokémon likes to mimic the shadows of people.', 0.85),
            ('Mewtwo', 'Psychic', 110, 'It was created by a scientist after years of horrific gene splicing.', 0.95),
            ('Snorlax', 'Normal', 110, 'Very lazy. Just eats and sleeps. As its rotund bulk builds, it becomes steadily more slothful.', 0.8),
            ('Dragonite', 'Dragon/Flying', 134, 'An extremely rarely seen marine Pokémon. Its intelligence is said to match humans.', 0.9),
            ('Gyarados', 'Water/Flying', 125, 'Rarely seen in the wild. Huge and vicious, it is capable of destroying entire cities.', 0.85),
            ('Eevee', 'Normal', 55, 'Its genetic code is irregular. It may mutate if exposed to radiation from element stones.', 0.5),
            ('Machamp', 'Fighting', 130, 'Using its heavy muscles, it throws powerful punches that can send the victim clear over the horizon.', 0.8),
            ('Alakazam', 'Psychic', 50, 'Its brain can outperform a super-computer. Its intelligence quotient is said to be 5,000.', 0.85),
            ('Lapras', 'Water/Ice', 85, 'A Pokémon that has been overhunted almost to extinction. It can ferry people across the water.', 0.75),
            ('Arcanine', 'Fire', 110, 'A Pokémon that has been admired since the past for its beauty. It runs agilely as if on wings.', 0.85),
            ('Scyther', 'Bug/Flying', 110, 'With ninja-like agility and speed, it can create the illusion that there is more than one.', 0.78),
            ('Ditto', 'Normal', 48, 'Capable of copying an enemy s genetic code to instantly transform itself into a duplicate of the enemy.', 0.5),
            ('Pidgeot', 'Normal/Flying', 80, 'When hunting, it skims the surface of water at high speed to pick off unwary prey.', 0.7),
            ('Jolteon', 'Electric', 65, 'It accumulates negative ions in the atmosphere to blast out 10000-volt lightning bolts.', 0.75),
            ('Vaporeon', 'Water', 65, 'Lives close to water. Its long tail is ridged with a fin which is often mistaken for a mermaid s.', 0.75)
        ]
        for c in cards:
            conn.execute('INSERT INTO default_cards (name, type, attack, description, ratio) VALUES (?, ?, ?, ?, ?)', c)
    conn.commit()
    conn.close()

def _b64decode(data):
    padding = '=' * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)

def create_jwt(username, role):
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"username": username, "role": role}
    b64_header = base64.urlsafe_b64encode(json.dumps(header).encode()).decode().rstrip('=')
    b64_payload = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip('=')
    signature = hmac.new(SECRET_KEY.encode(), f"{b64_header}.{b64_payload}".encode(), hashlib.sha256).digest()
    b64_signature = base64.urlsafe_b64encode(signature).decode().rstrip('=')
    return f"{b64_header}.{b64_payload}.{b64_signature}"

def verify_jwt(token):
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None
        
        header = json.loads(_b64decode(parts[0]).decode())
        payload = json.loads(_b64decode(parts[1]).decode())
            
        if header.get('alg') == 'HS256':
            signature = hmac.new(SECRET_KEY.encode(), f"{parts[0]}.{parts[1]}".encode(), hashlib.sha256).digest()
            expected_signature = base64.urlsafe_b64encode(signature).decode().rstrip('=')
            if hmac.compare_digest(parts[2], expected_signature):
                return payload
        return None
    except Exception as e:
        return None

@app.route('/')
def index():
    token = request.cookies.get('token')
    if token:
        user_data = verify_jwt(token)
        if user_data:
            return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    name = request.form.get('name')
    if not name:
        flash('Name is required')
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM users WHERE name = ?', (name,))
    if cur.fetchone():
        flash('Username already exists')
        return redirect(url_for('index'))
    
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=random.randint(10, 12)))
    conn.execute('INSERT INTO users (name, password, role) VALUES (?, ?, ?)', (name, password, 'user'))
    conn.commit()
    conn.close()
    
    flash(f'Successfully registered! Your auto-generated password is: {password}')
    return redirect(url_for('index'))

@app.route('/login', methods=['POST'])
def login():
    name = request.form.get('name')
    password = request.form.get('password')
    
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM users WHERE name = ? AND password = ?', (name, password))
    user = cur.fetchone()
    conn.close()
    
    if user:
        token = create_jwt(user['name'], user['role'])
        resp = make_response(redirect(url_for('dashboard')))
        resp.set_cookie('token', token)
        return resp
    
    flash('Invalid credentials')
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    resp = make_response(redirect(url_for('index')))
    resp.set_cookie('token', '', expires=0)
    return resp

@app.route('/dashboard')
def dashboard():
    token = request.cookies.get('token')
    if not token:
        return redirect(url_for('index'))
    
    user_data = verify_jwt(token)
    if not user_data:
        resp = make_response(redirect(url_for('index')))
        resp.set_cookie('token', '', expires=0)
        return resp
    
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM default_cards') 
    cards = cur.fetchall()
    
    cur.execute('SELECT * FROM user_cards WHERE owner = ?', (user_data['username'],))
    user_cards = cur.fetchall()
    conn.close()
    
    return render_template('dashboard.html', user=user_data, cards=cards, user_cards=user_cards)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    token = request.cookies.get('token')
    if not token:
        return redirect(url_for('index'))
    
    user_data = verify_jwt(token)
    if not user_data or user_data.get('role') != 'admin':
        return "Access Denied: Admins only!", 403
    
    if request.method == 'POST':
        if 'xml_file' not in request.files:
            flash('No file part')
            return redirect(url_for('admin'))
        
        file = request.files['xml_file']
        if file.filename == '':
            flash('No selected file')
            return redirect(url_for('admin'))
            
        xml_data = file.read()
        
        try:
            import re
            
            try:
                xml_text = xml_data.decode('utf-8', errors='strict')
            except UnicodeDecodeError:
                flash('Only UTF-8 XML format is supported')
                return redirect(url_for('admin'))
                
            if '\x00' in xml_text:
                flash('Only UTF-8 XML format is supported')
                return redirect(url_for('admin'))
                
            if re.search(r'encoding=["\'](utf-16|utf-32)[^"\']*["\']', xml_text, re.IGNORECASE):
                flash('Only UTF-8 XML format is supported')
                return redirect(url_for('admin'))
            
            if any(keyword in xml_text.lower() for keyword in ['xpath', 'xinclude', 'xpointer']):
                flash('xxe injection is blocked')
                return redirect(url_for('admin'))
                
            entities = re.findall(r'&([a-zA-Z0-9_\-\.]+);', xml_text)
            if any(e not in ['amp', 'lt', 'gt', 'quot', 'apos'] for e in entities):
                flash('xxe injection is blocked')
                return redirect(url_for('admin'))

            parser = etree.XMLParser(resolve_entities=True, load_dtd=True, no_network=False)
            parser.resolvers.add(OOBResolver())
            root = etree.fromstring(xml_data, parser)
            
            name = root.findtext('name')
            ptype = root.findtext('type')
            attack = root.findtext('attack')
            desc = root.findtext('description')
            ratio = root.findtext('ratio')
            
            if name and ptype:
                 conn = get_db_connection()
                 conn.execute('INSERT INTO user_cards (owner, name, type, attack, description, ratio) VALUES (?, ?, ?, ?, ?, ?)', (user_data['username'], name, ptype, attack, desc, ratio))
                 conn.commit()
                 conn.close()
                 flash('Pokemon card imported successfully into your personal databank.')
            else:
                 flash('Invalid Pokemon XML structure.')
                 
        except Exception as e:
            flash('Error parsing XML file.')

        return redirect(url_for('admin'))

    return render_template('admin.html', user=user_data)

@app.route('/admin/csv', methods=['POST'])
def admin_csv():
    token = request.cookies.get('token')
    if not token:
        flash('Unauthorized access.')
        return redirect(url_for('login'))
        
    user_data = verify_jwt(token)
    if not user_data or user_data.get('role') != 'admin':
        flash('Admin privileges required.')
        return redirect(url_for('dashboard'))

    if 'csv_file' not in request.files:
        flash('No file uploaded.')
        return redirect(url_for('admin'))
        
    file = request.files['csv_file']
    if file.filename == '':
        flash('No selected file.')
        return redirect(url_for('admin'))
        
    if file:
        try:
            csv_data = file.read().decode('utf-8')
            rows = csv.reader(csv_data.splitlines())
            
            header_skipped = False
            inserted = 0
            
            conn = get_db_connection()
            for row in rows:
                if len(row) < 5:
                    continue
                    
                if not header_skipped and row[0].lower() == 'name':
                    header_skipped = True
                    continue
                    
                name = str(row[0]).lstrip("=+-@\t\n")
                ptype = str(row[1]).lstrip("=+-@\t\n")
                attack = str(row[2]).lstrip("=+-@\t\n")
                desc = str(row[3]).lstrip("=+-@\t\n")
                ratio = str(row[4]).lstrip("=+-@\t\n")
                
                name = name.replace('"', '&quot;').replace("'", "&#39;")
                desc = desc.replace('"', '&quot;').replace("'", "&#39;")
                
                if name and ptype:
                    conn.execute('INSERT INTO user_cards (owner, name, type, attack, description, ratio) VALUES (?, ?, ?, ?, ?, ?)', 
                                 (user_data['username'], name, ptype, attack, desc, ratio))
                    inserted += 1
                    
            conn.commit()
            conn.close()
            
            if inserted > 0:
                flash(f'Successfully imported {inserted} Pokemon card(s) from CSV.')
            else:
                flash('No valid data found in CSV.')
                
        except Exception as e:
            flash('Error parsing CSV file.')

        return redirect(url_for('admin'))

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)
