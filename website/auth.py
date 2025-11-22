from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify, Response
from flask_login import login_user, logout_user, login_required, current_user
from .models import User, Departement, Enseignant
from werkzeug.security import generate_password_hash
from functools import wraps
import string
import secrets

auth = Blueprint('auth', __name__)

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role not in roles:
                flash('You do not have access to this page.', category='error')
                return redirect(url_for('auth.login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def generate_password(length=12):
    alphabet = string.ascii_letters + string.digits + string.punctuation
    password = ''.join(secrets.choice(alphabet) for i in range(length))
    return password

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        flash('You are already logged in.', category='success')
        if current_user.role == 'admin':
            return redirect(url_for('auth.users'))
        elif current_user.role == 'doyen':
            return redirect(url_for('views.home_doyen'))
        elif current_user.role == 'ChefDep':
            return redirect(url_for('views.home_chefDep', data=str(current_user.enseignant)))
        else:
            return redirect(url_for('views.profil_enseignant', data=str(current_user.enseignant)))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.get_by_email(email)
        if user and user.check_password(password):
            login_user(user)
            flash('Login successful.', category='success')
            if user.role == 'admin':
                return redirect(url_for('auth.users'))
            elif user.role == 'doyen':
                return redirect(url_for('views.home_doyen'))
            elif user.role == 'ChefDep':
                return redirect(url_for('views.home_chefDep', data=str(user.enseignant)))
            else:
                return redirect(url_for('views.profil_enseignant', data=str(current_user.enseignant)))
        else:
            flash('Invalid username or password', category='error')
            return redirect(url_for('auth.login'))
    
    return render_template('login.html', user=current_user)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/users', methods=['POST','GET'])
@login_required
@role_required('admin')
def users():
    all_users = User.get_all()
    return render_template('user.html', all_users=all_users, user=current_user)

@auth.route('/ajout_user', methods=['POST','GET'])
@login_required
@role_required('admin')
def ajout_user():
    all_departements = Departement.get_all()
    all_enseignants = Enseignant.get_all()

    if request.method == 'POST':
        role = request.form.get('role')
        lastname = request.form.get('lastname')
        firstname = request.form.get('firstname')
        email = request.form.get('email')
        password = request.form.get('password')
        if role == 'None':
            flash('Role required.', category='error')
        elif role == 'doyen':
            new_user = User(firstname, lastname, email, role, password)
            new_user.save()
        else:
            existing_enseignant = Enseignant.get_by_email(email)
            if existing_enseignant :
                if existing_enseignant.firstname != firstname or existing_enseignant.lastname != lastname:
                    flash("Informations don't match.", category='error')
                else:
                    enseignant = existing_enseignant._id
                    new_user = User(firstname, lastname, email, role, password, enseignant)
                    new_user.save()
            else:
                flash('Enseignant doesnt exists.', category='error')
                
    return render_template('ajout-user.html', departements=all_departements, enseignants=all_enseignants, user=current_user)

@auth.route('/delete-user', methods=['POST'])
@login_required
@role_required('admin')
def delete_user():
    user_id = request.form.get('user_id')
    user = User.get_by_id(user_id)
    if user is None:
        flash('User not found.', category='error')
    else:
        user.delete()

    return Response(status=204)


@auth.route('/generate_password', methods=['GET'])
@login_required
@role_required('admin')
def generate():
    if request.method == 'GET':
        password = generate_password()
        return jsonify({'password': password})