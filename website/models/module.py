from .. import create_database
from flask import flash
from bson import ObjectId
from .enseignant import Enseignant

db = create_database()

class Module:
    collection = db.get_collection('module')

    def __init__(self, code, intitule, departement, semester, type, credit, langue, mode, objectifs, description, isAff=0, filiere=None, prerequi=None , enseignant=None, _id=None):
        self.code = code
        self.intitule = intitule.upper()
        self.departement = departement
        self.filiere = filiere
        self.semester = semester
        self.type = type
        self.credit = credit
        self.langue = langue
        self.mode = mode
        self.objectifs = objectifs
        self.description = description
        self.isAff = isAff
        self.prerequi = prerequi
        self.enseignant = enseignant
        self._id = _id

    def save(self):
        existing_module = self.collection.find_one({"intitule": self.intitule})
        if existing_module:
            flash('Module exists.', category='error')
            return None 
        else:
            module_data = self.to_dict()
            module_id = self.collection.insert_one(module_data).inserted_id
            if module_id:
                flash('Module added successfully.', category='success')
                return module_id
            else:
                flash('Failed to add module.', category='error')
                return None

    def modify(self, new_data):
        modify_count = self.collection.update_one({"_id": ObjectId(self._id)}, {"$set": new_data}).modified_count
        if modify_count > 0:
            flash('Module modified successfully.', category='success')
        else:
            flash('Failed to modify module.', category='error')

    def delete(self):
        delete_count = self.collection.delete_one({"_id": ObjectId(self._id)}).deleted_count
        if delete_count > 0:
            flash('Module deleted successfully.', category='success')
        else:
            flash('Failed to delete module.', category='error')

    def to_dict(self):
        return {
            "code": self.code,
            "intitule" : self.intitule,
            "departement" : self.departement,
            "filiere" : self.filiere,
            "semester" : self.semester,
            "type" : self.type,
            "credit" : self.credit,
            "langue" : self.langue,
            "mode" : self.mode,
            "objectifs" : self.objectifs,
            "description" : self.description,
            "isAff" : self.isAff,
            "prerequi" : self.prerequi,
            "enseignant" : self.enseignant
        }

    @classmethod
    def get_all(cls):
        module_objects = []
        module_data_list = cls.collection.find()
        for module_data in module_data_list:
            module_objects.append(cls(
                code = module_data['code'],
                intitule = module_data['intitule'], 
                departement = module_data['departement'],
                filiere = module_data['filiere'],
                semester = module_data['semester'],
                type = module_data['type'],
                credit = module_data['credit'],
                langue = module_data['langue'],
                mode = module_data['mode'],
                objectifs = module_data['objectifs'],
                description = module_data['description'],
                isAff = module_data['isAff'],
                prerequi = module_data['prerequi'],
                enseignant = module_data['enseignant'],
                _id = module_data['_id']
            ))
        return module_objects

    @classmethod
    def get_by_id(cls, module_id):
        module_data = cls.collection.find_one({"_id": ObjectId(module_id)})
        if module_data:
            return cls(
                code = module_data['code'],
                intitule = module_data['intitule'], 
                departement = module_data['departement'],
                filiere = module_data['filiere'],
                semester = module_data['semester'],
                type = module_data['type'],
                credit = module_data['credit'],
                langue = module_data['langue'],
                mode = module_data['mode'],
                objectifs = module_data['objectifs'],
                description = module_data['description'],
                isAff = module_data['isAff'],
                prerequi = module_data['prerequi'],
                enseignant = module_data['enseignant'],
                _id = module_data['_id']
            )
            
        return None

    def get_coord(self):
        all_enseignants = Enseignant.get_all()
        for enseignant in all_enseignants:
            if enseignant._id == self.enseignant:
                return enseignant
        return None

    @classmethod
    def get_by_filiere(cls, filiere_id):
        modules_data = cls.collection.find({"filiere": ObjectId(filiere_id)})
        modules = []
        
        for module_data in modules_data:
            module = cls(
                code=module_data['code'],
                intitule=module_data['intitule'], 
                departement=module_data['departement'],
                filiere=module_data['filiere'],
                semester=module_data['semester'],
                type=module_data['type'],
                credit=module_data['credit'],
                langue=module_data['langue'],
                mode=module_data['mode'],
                objectifs=module_data['objectifs'],
                description=module_data['description'],
                isAff=module_data['isAff'],
                prerequi=module_data['prerequi'],
                enseignant=module_data['enseignant'],
                _id=module_data.get('_id')
            )
            modules.append(module)

        return modules if modules else None