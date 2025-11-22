from flask_login import UserMixin
from .. import create_database
from bson import ObjectId
from flask_bcrypt import Bcrypt
from flask import flash

bcrypt = Bcrypt()

db = create_database()

class User(UserMixin):
    collection = db.get_collection('user')

    def __init__(self, firstname, lastname, email, role, password, enseignant=None, password_hash=None, _id=None):
        self.firstname = firstname.upper()
        self.lastname = lastname.upper()
        self.email = email
        self.role = role
        self.password = password
        self.password_hash = bcrypt.generate_password_hash(self.password).decode('utf-8')
        self._id = _id
        self.enseignant= enseignant

    def check_password(self, password_entered):
        return bcrypt.check_password_hash(self.password, password_entered)

    def save(self):
        existing_user = self.get_by_email(self.email)
        if existing_user:
            flash('User exists', category='error')
        else:
            user_data = self.to_dict()
            user_id = self.collection.insert_one(user_data).inserted_id
            if user_id:
                flash('User added successfully.', category='success')
                return user_id
            else:
                flash('Failed to add user.', category='error')
                return None

    def delete(self):
        delete_count = self.collection.delete_one({"_id": ObjectId(self._id)}).deleted_count
        if delete_count > 0:
            flash('User deleted successfully.', category='success')
        else:
            flash('Failed to delete user.', category='error')

    @classmethod
    def get_by_email(cls, email):
        data = cls.collection.find_one({"email": email})
        if data:
            return cls(
                firstname=data['firstname'],
                lastname=data['lastname'],
                email=data['email'],
                role=data['role'],
                password=data['password'],
                enseignant=data['enseignant'],
                _id=data['_id']
            )

    @classmethod
    def get_by_id(cls, user_id):
        data = cls.collection.find_one({"_id": ObjectId(user_id)})
        if data:
            return cls(
                firstname=data['firstname'],
                lastname=data['lastname'],
                email=data['email'],
                role=data['role'],
                password=data['password'],
                enseignant=data['enseignant'],
                _id=data["_id"]
            )

    def get_id(self):
        return str(self._id)

    def to_dict(self):
        return {
            "firstname" : self.firstname,
            "lastname" : self.lastname,
            "email" : self.email,
            "role" : self.role,
            "password" : self.password_hash,
            "enseignant" : self.enseignant,
        }

    @classmethod
    def get_all(cls):
        users = cls.collection.find()
        return [cls(
            firstname=user['firstname'],
            lastname=user['lastname'],
            email=user['email'],
            role=user['role'],
            password=user['password'],
            _id=user['_id'],
            enseignant=user['enseignant']
        ) for user in users]