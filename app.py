import os
from flask import Flask, render_template, request, redirect, url_for, send_file
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configures SQLite locally, or PostgreSQL/MySQL when deployed via DATABASE_URL
db_url = os.environ.get('DATABASE_URL', 'sqlite:///addressbook.db')
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Model
class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=True)

# Create database tables automatically
with app.app_context():
    db.create_all()

# 1. View all contacts & Add new contact
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        
        new_contact = Contact(name=name, phone=phone, email=email)
        db.session.add(new_contact)
        db.session.commit()
        return redirect(url_for('index'))
    
    contacts = Contact.query.all()
    return render_template('index.html', contacts=contacts)

# 2. Delete a contact by ID
@app.route('/delete/<int:id>')
def delete_contact(id):
    contact = Contact.query.get_or_404(id)
    db.session.delete(contact)
    db.session.commit()
    return redirect(url_for('index'))

# 3. Edit an existing contact
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_contact(id):
    contact = Contact.query.get_or_404(id)
    if request.method == 'POST':
        contact.name = request.form['name']
        contact.phone = request.form['phone']
        contact.email = request.form['email']
        db.session.commit()
        return redirect(url_for('index'))
    
    return render_template('edit.html', contact=contact)

# 4. Download raw SQLite database file directly from browser
@app.route('/download-db')
def download_db():
    # SQLite file path inside instance or root folder
    db_path = os.path.join(app.root_path, 'instance', 'addressbook.db')
    
    # Fallback if SQLite is saved directly in root directory
    if not os.path.exists(db_path):
        db_path = os.path.join(app.root_path, 'addressbook.db')

    if os.path.exists(db_path):
        return send_file(db_path, as_attachment=True)
    else:
        return "Database file not found on server.", 404

if __name__ == '__main__':
    app.run(debug=True)