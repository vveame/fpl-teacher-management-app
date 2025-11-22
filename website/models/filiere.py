from .. import create_database
from flask import flash
from bson import ObjectId
from .enseignant import Enseignant
from .module import Module
from .responsibility import Responsibility
import string

db = create_database()

class Filiere:
    collection = db.get_collection('filiere')

    def __init__(self, intitule, type, departement, context, chefFil=None, _id=None, abbreviation=None):
        self.intitule = intitule.upper()
        self.type = type
        self.departement = departement
        self.context = context
        self.chefFil = chefFil
        self._id = _id
        self.abbreviation = abbreviation

    def save(self):
        existing_filiere = self.collection.find_one({"intitule": self.intitule})
        if existing_filiere:
            flash('Filiere exists.', category='error')
            return None

        filiere_data = self.to_dict()
        filiere_data.abbreviation = self.create_abbreviation(self.intitule)

        filiere_id = self.collection.insert_one(filiere_data).inserted_id
        if filiere_id:
            flash('Filiere added successfully.', category='success')
            return filiere_id
        else:
            flash('Failed to add filiere.', category='error')
            return None

    def modify(self, new_data):
        modify_count = self.collection.update_one({"_id": self._id}, {"$set": new_data}).modified_count
        if modify_count > 0:
            flash('Filiere modified successfully.', category='success')
        else:
            flash('Failed to modify filiere.', category='error')

    def delete(self):
        enseignant = Enseignant.get_by_id(self.chefFil)
        if enseignant:
            responsibility = Responsibility.get_by_enseignant(enseignant._id)
            responsibility.delete()
        
        modules = Module.get_by_filiere(self._id)
        if modules:
            for module in modules:
                module.filiere = None
                module.modify()
        
        delete_count = self.collection.delete_one({"_id": self._id}).deleted_count
        if delete_count > 0:
            flash('Filiere deleted successfully.', category='success')
        else:
            flash('Failed to delete filiere.', category='error')

    def create_abbreviation(self, input_string):
        input_string = input_string.translate(str.maketrans('', '', string.punctuation))
        words = input_string.split()
        abbreviation = ''.join(word[0] for word in words if len(word) <= 3).upper()
        return abbreviation

    @classmethod
    def get_by_id(cls, filiere_id):
        filiere_data = cls.collection.find_one({"_id": ObjectId(filiere_id)})
        if filiere_data:
            return cls(
                intitule=filiere_data['intitule'],
                abbreviation=filiere_data['abbreviation'],
                type=filiere_data['type'],
                departement=filiere_data['departement'],
                context=filiere_data['context'],
                chefFil=filiere_data.get('chefFil'),
                _id=filiere_data['_id']
            )
        return None

    @classmethod
    def get_all(cls):
        filiere_objects = []
        filiere_data_list = cls.collection.find()
        for filiere_data in filiere_data_list:
            filiere_objects.append(cls(
                intitule=filiere_data['intitule'],
                abbreviation=filiere_data['abbreviation'],
                type=filiere_data['type'],
                departement=filiere_data['departement'],
                context=filiere_data['context'],
                chefFil=filiere_data.get('chefFil'),
                _id=filiere_data['_id']
            ))
        return filiere_objects

    def get_chef(self):
        all_enseignants = Enseignant.get_all()
        for enseignant in all_enseignants:
            responsibility = Responsibility.get_by_enseignant(enseignant._id)
            if self.chefFil == enseignant._id and responsibility.type == 'ChefFil':
                return enseignant
        return None

    def to_dict(self):
        return {
            "intitule": self.intitule,
            "abbreviation": self.create_abbreviation(intitule.upper()),
            "type": self.type,
            "departement": self.departement,
            "context": self.context,
            "chefFil": self.chefFil
        }

    