from .. import create_database
from flask import flash
from bson import ObjectId

db = create_database()

class Responsibility:
    collection = db.get_collection('responsibility')

    def __init__(self, type, date_debut, date_fin, enseignant, _id=None):
        self.type = type
        self.date_debut = date_debut
        self.date_fin = date_fin
        self.enseignant = enseignant
        self._id = _id

    def to_dict(self):
        return {
            "type": self.type,
            "date_debut": self.date_debut,
            "date_fin": self.date_fin,
            "enseignant" : self.enseignant
        }

    def save(self):
        responsibility_data = self.to_dict()
        responsibility_id = self.collection.insert_one(responsibility_data).inserted_id
        if responsibility_id:
            flash('Responsibility added successfully.', category='success')
            return responsibility_id
        else:
            flash('Failed to add responsibility.', category='error')
            return None

    def modify(self, new_data):
        modify_count = self.collection.update_one({"_id": self._id}, {"$set": new_data}).modified_count
        if modify_count > 0:
            flash('Responsibility modified successfully.', category='success')
        else:
            flash('Failed to modify responsibility.', category='error')

    def delete(self):
        delete_count = self.collection.delete_one({"_id": self._id}).deleted_count
        if delete_count > 0:
            flash('Responsibility deleted successfully.', category='success')
        else:
            flash('Failed to delete responsibility.', category='error')

    @classmethod
    def get_by_enseignant(cls, enseignant_id):
        responsibility_data = cls.collection.find_one({"enseignant": ObjectId(enseignant_id)})
        if responsibility_data:
            return cls(
                type=responsibility_data['type'],
                date_debut=responsibility_data['date_debut'],
                date_fin=responsibility_data['date_fin'],
                enseignant=responsibility_data['enseignant'],
                _id=responsibility_data.get('_id') 
        )
        return None
