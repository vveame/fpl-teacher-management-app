from .. import create_database
from flask import flash
from bson import ObjectId

db = create_database()

class Research:
    collection = db.get_collection('research')
    
    def __init__(self, intitule, etablissement, publications, departement, enseignant, _id=None):
        self.intitule = intitule
        self.etablissement = etablissement
        self.publications = publications
        self.departement = departement
        self.enseignant = enseignant
        self._id = _id

    def to_dict(self):
        return {
            "intitule" : self.intitule,
            "etablissement" : self.etablissement,
            "publications" : self.publications,
            "departement" : self.departement,
            "enseignant" : self.enseignant
        }

    def save(self):
        research_data = self.to_dict()
        research_id = self.collection.insert_one(research_data).inserted_id
        if research_id:
            flash('Research added successfully.', category='success')
            return research_id
        else:
            flash('Failed to add research.', category='error')
            return None

    def modify(self, new_data):
        modify_count = self.collection.update_one({"_id": self._id}, {"$set": new_data}).modified_count
        if modify_count > 0:
            flash('Research modified successfully.', category='success')
        else:
            flash('Failed to modify research.', category='error')
    
    def delete(self):
        delete_count = self.collection.delete_one({"_id": self._id}).deleted_count
        if delete_count > 0:
            flash('Research deleted successfully.', category='success')
        else:
            flash('Failed to delete research.', category='error')

    @classmethod
    def get_by_enseignant(cls, enseignant_id):
        research_data = cls.collection.find_one({"enseignant": ObjectId(enseignant_id)})
        if research_data:
            return cls(
                intitule=research_data['intitule'],
                etablissement=research_data['etablissement'],
                publications=research_data['publications'],
                departement=research_data['departement'],
                enseignant=research_data['enseignant'],
                _id=research_data.get('_id') 
        )
        return None