from .. import create_database
from flask import flash
from bson import ObjectId

db = create_database()

class Document:
    collection = db.get_collection('document')

    def __init__(self, type, intitule, contenu, volume, module, _id=None):
        self.type = type
        self.intitule = intitule
        self.contenu = contenu
        self.volume = volume
        self.module = module
        self._id = _id

    def save(self):
        existing_document = self.collection.find_one({'type':self.type})
        if existing_document :
            flash('Document exists.', category='error')
        else:
            document_data = self.to_dict()
            document_id = self.collection.insert_one(document_data).inserted_id
            if document_id :
                flash('Document added successfully', category='success')
                return document_id
            else :
                flash('Failed to add document.', category='error')
                return None
    
    def modify(self, new_data):
        modify_count = self.collection.update_one({"_id": self._id}, {"$set": new_data}).modified_count
        if modify_count > 0:
            flash('Document modified successfully.', category='success')
        else:
            flash('Failed to modify document.', category='error')

    def delete(self):
        delete_count = self.collection.delete_one({"_id": self._id}).deleted_count
        if delete_count > 0:
            flash('Document deleted successfully.', category='success')
        else:
            flash('Failed to delete document.', category='error')

    @classmethod
    def get_by_module(cls, module_id):
        documents_data = cls.collection.find({'module': ObjectId(module_id)})
        documents = []
        
        for document_data in documents_data:
            document = cls(
                type=document_data['type'],
                intitule=document_data['intitule'],
                contenu=document_data['contenu'],
                volume=document_data['volume'],
                module=document_data['module'],
                _id=document_data.get('_id')
            )
            documents.append(document)

        return documents if documents else None
    
    def to_dict(self):
        return {
            'type': self.type,
            'intitule': self.intitule,
            'contenu': self.contenu,
            'volume': self.volume,
            'module': self.module,
        }