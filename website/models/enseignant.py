from .. import create_database
from flask import flash
from bson import ObjectId
from .research import Research
from .responsibility import Responsibility

db = create_database()

class Enseignant:
    collection = db.get_collection('enseignant')

    def __init__(self, firstname, lastname, sexe, birthday, family, mobile, email, address, recruitment_date, grade, departement, specialty, _id=None):
        self.firstname = firstname
        self.lastname = lastname
        self.sexe = sexe
        self.birthday = birthday
        self.family = family
        self.mobile = mobile
        self.email = email
        self.address = address
        self.recruitment_date = recruitment_date
        self.grade = grade
        self.departement = departement
        self.specialty = specialty
        self._id = _id

    def save(self):
        existing_enseignant = self.collection.find_one({"firstname": self.firstname, "lastname": self.lastname})
        if existing_enseignant:
            flash('Enseignant exists.', category='error')
        elif self.get_by_email(self.email):
            flash('Email is already in use.', category='error')
        else:
            enseignant_data = self.to_dict()
            enseignant_id = self.collection.insert_one(enseignant_data).inserted_id
            if enseignant_id:
                flash('Enseignant added successfully.', category='success')
                return enseignant_id
            else:
                flash('Failed to add enseignant.', category='error')
                return None

    def modify(self, new_data):
        modify_count = self.collection.update_one({"_id": self._id}, {"$set": new_data}).modified_count
        if modify_count > 0:
            flash('Enseignant modified successfully.', category='success')
        else:
            flash('Failed to modify enseignant.', category='error')

    def delete(self):
        research = Research.get_by_enseignant(self._id)
        responsibility = Responsibility.get_by_enseignant(self._id)
        if research:
            research.delete()
        
        if responsibility :
            responsibility.delete()

        delete_count = self.collection.delete_one({"_id": self._id}).deleted_count
        if delete_count > 0:
            flash('Enseignant deleted successfully.', category='success')
        else:
            flash('Failed to delete enseignant.', category='error')
    
    @classmethod
    def get_all(cls):
        enseignant_objects = []
        enseignant_data_list = cls.collection.find()
        for enseignant_data in enseignant_data_list:
            enseignant_object = cls(
                firstname=enseignant_data['firstname'],
                lastname=enseignant_data['lastname'],
                sexe=enseignant_data['sexe'],
                birthday=enseignant_data['birthday'],
                family=enseignant_data['family'],
                mobile=enseignant_data['mobile'],
                email=enseignant_data['email'],
                address=enseignant_data['address'],
                recruitment_date=enseignant_data['recruitment_date'],
                grade=enseignant_data['grade'],
                departement=enseignant_data['departement'],
                specialty=enseignant_data['specialty'],
                _id=enseignant_data.get('_id')  # Optional: get _id if it exists
            )
            enseignant_objects.append(enseignant_object)
        return enseignant_objects

    @classmethod
    def get_by_id(cls, enseignant_id):
        enseignant_data = cls.collection.find_one({"_id": ObjectId(enseignant_id)})
        if enseignant_data:
            return cls(**enseignant_data)
        return None

    @classmethod
    def get_by_email(cls, email):
        enseignant_data = cls.collection.find_one({"email": email})
        if enseignant_data:
            return cls(**enseignant_data)
        return None

    @classmethod
    def get_by_departement(cls, departement):
        documents_data = cls.collection.find({'departement': departement})
        enseignants = []
        
        for document_data in documents_data:
            enseignant = cls(
                firstname=document_data['firstname'],
                lastname=document_data['lastname'],
                sexe=document_data['sexe'],
                birthday=document_data['birthday'],
                family=document_data['family'],
                mobile=document_data['mobile'],
                email=document_data['email'],
                address=document_data['address'],
                recruitment_date=document_data['recruitment_date'],
                grade=document_data['grade'],
                departement=document_data['departement'],
                specialty=document_data['specialty'],
                _id=document_data.get('_id')
            )
            enseignants.append(enseignant)

        return enseignants if enseignants else None

    def to_dict(self):
        return {
            "firstname": self.firstname,
            "lastname": self.lastname,
            "sexe": self.sexe,
            "birthday": self.birthday,
            "family": self.family,
            "mobile": self.mobile,
            "email": self.email,
            "address": self.address,
            "recruitment_date": self.recruitment_date,
            "grade": self.grade,
            "departement": self.departement,
            "specialty": self.specialty
        }