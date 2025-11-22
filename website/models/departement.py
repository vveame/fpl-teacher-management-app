from .. import create_database
from flask import flash
from bson import ObjectId
from .enseignant import Enseignant
from .filiere import Filiere
from .module import Module
from .responsibility import Responsibility

db = create_database()

class Departement:
    collection = db.get_collection('departement')

    def __init__(self, intitule, _id=None):
        self.intitule = intitule.upper()
        self._id = _id

    def save(self):
        existing_departement = self.collection.find_one({"intitule": self.intitule})
        if existing_departement:
            flash('Departement exists.', category='error')
        else:
            departement_data = self.to_dict()
            departement_id = self.collection.insert_one(departement_data).inserted_id
            if departement_id:
                flash('Departement added successfully.', category='success')
                return departement_id
            else:
                flash('Failed to add departement.', category='error')
                return None

    def modify(self, new_data):
        modify_count = self.collection.update_one({"_id": self._id}, {"$set": new_data}).modified_count
        if modify_count > 0:
            flash('Departement modified successfully.', category='success')
        else:
            flash('Failed to modify departement.', category='error')

    def delete(self):
        filieres = Filiere.get_all()
        enseignants = Enseignant.get_all() 
        modules = Module.get_all() 
        if filieres:
            for filiere in filieres:
                if filiere.departement == self._id:
                    filiere.delete()
        
        if enseignants :
            for enseignant in enseignants:
                if enseignant.departement == self._id:
                    enseignant.delete()
                
        if modules:
            for module in modules:
                if module.departement == self._id:
                    module.delete()
        delete_count = self.collection.delete_one({"_id": self._id}).deleted_count
        if delete_count > 0:
            flash('Departement deleted successfully.', category='success')
        else:
            flash('Failed to delete departement.', category='error')

    @classmethod
    def get_all(cls):
        departement_objects = []
        departement_data_list = cls.collection.find()
        for departement_data in departement_data_list:
            departement_object = cls(
                intitule=departement_data['intitule'],
                _id=departement_data.get('_id')
            )
            departement_objects.append(departement_object)
        return departement_objects

    @classmethod
    def get_by_id(cls, departement_id):
        departement_data = cls.collection.find_one({"_id": ObjectId(departement_id)})
        if departement_data:
            return cls(**departement_data)
        return None

    def get_chef(self):
        all_enseignants = Enseignant.get_all()
        for enseignant in all_enseignants:
            responsibility = Responsibility.get_by_enseignant(enseignant._id)
            if enseignant.departement == self._id and responsibility and responsibility.type == 'ChefDep':
                return enseignant
        return None

    def to_dict(self):
        return {
            "intitule": self.intitule
        }
