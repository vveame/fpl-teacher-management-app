import json, string
from bson import ObjectId
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from .models import Enseignant, Departement, Responsibility, Research, Filiere, Module, Document
from flask_login import login_required, current_user
from .auth import role_required

views = Blueprint('views', __name__)

@views.route('/')
@login_required
def home():
    if current_user.role == 'admin':
        return redirect(url_for('auth.users'))
    elif current_user.role == 'doyen':
        return redirect(url_for('views.home_doyen'))
    elif current_user.role == 'ChefDep':
        return redirect(url_for('views.home_chefDep', data=str(current_user.enseignant)))
    else:
        return redirect(url_for('views.profil_enseignant', data=str(current_user.enseignant)))

    return render_template('home.html', user=current_user)

#enseignant

@views.route('/enseignants', methods=['GET', 'POST'])
@role_required('doyen')
@login_required
def enseignants():
        #data collect
        all_enseignants = Enseignant.get_all()
        all_departements = Departement.get_all()

        for enseignant in all_enseignants:
            departement_id = enseignant.departement
            departement = Departement.get_by_id(departement_id)
            enseignant.departement_name = departement.intitule

        return render_template('enseignant.html', all_enseignants=all_enseignants, all_departements=all_departements, user=current_user)

@views.route('/enseignants_departement', methods=['GET','POST'])
@login_required
@role_required('ChefDep')
def enseignants_departement():
    chef_id = request.args.get('data')
    chef = Enseignant.get_by_id(chef_id)

    if chef is None:
        flash('No chef', category='error')
    all_enseignants = Enseignant.get_all()
    filtered_enseignants = []

    for enseignant in all_enseignants:
        if enseignant.departement == chef.departement:
            filtered_enseignants.append(enseignant)

    no_enseignants_found = len(filtered_enseignants) == 0

    return render_template("enseignant-departement.html", all_enseignants=filtered_enseignants, no_enseignants_found=no_enseignants_found, user=current_user)

@views.route('/profil_enseignant', methods=['GET','POST'])
@login_required
def profil_enseignant():
    enseignant_id = request.args.get('data')
    enseignant = Enseignant.get_by_id(enseignant_id)

    departement_id = enseignant.departement if enseignant else None
    departement = Departement.get_by_id(departement_id)
    if departement:
        enseignant.departement_name = departement.intitule

    research = Research.get_by_enseignant(enseignant_id)
    if research:
        departement_research = Departement.get_by_id(research.departement)
        research.departement_name = departement.intitule

    responsibility = Responsibility.get_by_enseignant(enseignant_id)

    filtered_modules = []
    all_modules = Module.get_all()
    all_filieres = Filiere.get_all()

    for module in all_modules:
        filiere_id = module.filiere
        filiere = Filiere.get_by_id(filiere_id)
        module.filiere_name = filiere.intitule
        if enseignant and module.enseignant == enseignant._id and module.isAff == 2:
            filtered_modules.append(module)

    no_modules_found = len(filtered_modules) == 0

    return render_template('profil-enseignant.html', no_modules_found=no_modules_found, research=research, responsibility=responsibility, modules=filtered_modules, all_filieres=all_filieres, enseignant=enseignant, user=current_user)

@views.route('/ajout_enseignant', methods=['GET', 'POST'])
@login_required
@role_required('doyen')
def ajout_enseignant():
    all_departements = Departement.get_all()
    all_filieres = Filiere.get_all()

    if request.method == 'POST':
        # Personal information
        firstname = request.form.get('firstname').upper()
        lastname = request.form.get('lastname').upper()
        sexe = request.form.get('sexe')
        birthday = request.form.get('birthday')
        family = request.form.get('family')
        mobile = request.form.get('mobile')
        email = request.form.get('email')
        address = request.form.get('address')
        
        # Professional information
        recruitment_date = request.form.get('recruitment_date')
        grade = request.form.get('grade')
        
        # Pedagogical information
        departement = ObjectId(request.form.get('departement'))
        specialty = request.form.get('specialty')
        responsibility = request.form.get('responsibility')
        filiere_associated = request.form.get('filiere_associated')
        research = request.form.get('recherche')
        if family == 'None':
            flash('Family status required', category='error')
        elif grade == 'None':
            flash('Grade required', category='error')
        elif departement == 'None':
            flash('Departement required', category='error')
        elif responsibility != 'None':
            date_debut_resp = request.form.get('date_debut_resp')
            date_fin_resp = request.form.get('date_fin_resp')

            if responsibility == 'ChefFil' :
                if filiere_associated == 'None':
                    flash('Filiere required', category='error')
                else:
                    filiere = Filiere.get_by_id(filiere_associated)
                    if filiere.chefFil:
                        flash('Coordonnateur exists.', category='error')
                    else:
                        filiere.chefFil = enseignant_id
                        filiere.modify(filiere.to_dict())

                        new_responsibility = Responsibility(responsibility, date_debut_resp, date_fin_resp, enseignant_id)
                        new_responsibility.save()

            elif responsibility == 'ChefDep':
                departement_exist = Departement.get_by_id(departement)
                if departement_exist.get_chef():
                    flash('Chef de département exits.', category='error')
                else:
                    new_responsibility = Responsibility(responsibility, date_debut_resp, date_fin_resp, enseignant_id)
                    new_responsibility.save()

        elif research == 'other':
            intitule_recherche = request.form.get('intitule_recherche')
            etablissement_recherche = request.form.get('etablissement_recherche')
            publication_recherche = request.form.get('publication_recherche')
            departement_recherche = ObjectId(request.form.get('departement_recherche'))
            new_research = Research(intitule_recherche, etablissement_recherche, publication_recherche, departement_recherche, enseignant_id)
            new_research.save()
        else:
            new_enseignant = Enseignant(firstname, lastname, sexe, birthday, family, mobile, email, address, recruitment_date, grade, departement, specialty)
            enseignant_id = new_enseignant.save()
            
    return render_template('ajout-enseignant.html', departements=all_departements, all_filieres=all_filieres, user=current_user)

@views.route('/modify-enseignant', methods=['GET', 'POST'])
@login_required
def modify_enseignant():
    enseignant_id = request.args.get('data')
    enseignant = Enseignant.get_by_id(enseignant_id)

    all_departements = Departement.get_all()
    all_filieres = Filiere.get_all()

    if request.method == 'POST':
        # Personal information
        firstname = request.form.get('firstname').upper()
        lastname = request.form.get('lastname').upper()
        sexe = request.form.get('sexe')
        birthday = request.form.get('birthday')
        family = request.form.get('family')
        mobile = request.form.get('mobile')
        email = request.form.get('email')
        address = request.form.get('address')
        
        # Professional information
        recruitment_date = request.form.get('recruitment_date')
        grade = request.form.get('grade')
        
        # Pedagogical information
        departement = ObjectId(request.form.get('departement'))
        specialty = request.form.get('specialty')
        responsibility = request.form.get('responsibility')
        filiere_associated = request.form.get('filiere_associated')
        research = request.form.get('recherche')

        if firstname and firstname != enseignant.firstname :
            enseignant.firstname = firstname
        if lastname and lastname != enseignant.lastname :
            enseignant.lastname = lastname
        if sexe != enseignant.sexe :
            enseignant.sexe = sexe
        if birthday and birthday != enseignant.birthday:
            enseignant.birthday = birthday
        if family != 'None' and family != enseignant.family:
            enseignant.family = family
        if mobile and mobile != enseignant.mobile:
            enseignant.mobile = mobile
        if email and email != enseignant.email:
            enseignant.email = email
        if address and address != enseignant.address:
            enseignant.address = address
        if recruitment_date and recruitment_date != enseignant.recruitment_date:
            enseignant.recruitment_date = recruitment_date
        if grade != 'None' and grade != enseignant.grade:
            enseignant.grade = grade
        if departement != 'None' and departement != enseignant.departement:
            enseignant.departement = departement
        if specialty and specialty != enseignant.specialty:
            enseignant.specialty = specialty

        registed_responsibility = Responsibility.get_by_enseignant(enseignant_id)
        registed_research = Research.get_by_enseignant(enseignant_id)

        if responsibility != 'None':
            date_debut_resp = request.form.get('date_debut_resp')
            date_fin_resp = request.form.get('date_fin_resp')

            if registed_responsibility:
                registed_responsibility.type = responsibility
                registed_responsibility.date_debut = date_debut_resp
                registed_responsibility.date_fin = date_fin_resp
            else:
                new_responsibility = Responsibility(responsibility, date_debut_resp, date_fin_resp, enseignant._id)

            if responsibility == 'ChefFil' and responsibility != registed_responsibility.type:
                if filiere_associated == 'None':
                    flash('Filiere required', category='error')
                else:
                    filiere = Filiere.get_by_id(filiere_associated)
                    if filiere.get_chef():
                        flash('Coordonnateur exists.', category='error')
                    else:
                        filiere.chefFil = enseignant_id
                        filiere.modify(filiere.to_dict())
                        registed_responsibility.modify(registed_responsibility.to_dict()) if registed_responsibility else None
                        new_responsibility.save() if new_responsibility else None
            elif responsibility == 'ChefDep' and responsibility != registed_responsibility.type:
                departement_exist = Departement.get_by_id(departement)
                if departement_exist.get_chef():
                    flash('Chef de département exists.', category='error')
                else:
                    registed_responsibility.modify(registed_responsibility.to_dict()) if registed_responsibility else None
                    new_responsibility.save() if new_responsibility else None
            elif responsibility == 'None':
                registed_responsibility.delete() if registed_responsibility else None

        if research == 'None':
            registed_research.delete() if registed_research else None
        elif research == 'other':
            intitule_recherche = request.form.get('intitule_recherche')
            etablissement_recherche = request.form.get('etablissement_recherche')
            publication_recherche = request.form.get('publication_recherche')
            departement_recherche = ObjectId(request.form.get('departement_recherche')) if request.form.get('departement_recherche') and request.form.get('departement_recherche') != 'None' else None

            if departement_recherche == 'None':
                flash('Departement required.', category='error')
            else:
                if registed_research:
                    if intitule_recherche and intitule_recherche != registed_research.intitule:
                        registed_research.intitule = intitule_recherche
                    if etablissement_recherche and etablissement_recherche != registed_research.etablissement:
                        registed_research.etablissement = etablissement_recherche
                    if publication_recherche and publication_recherche != registed_research.publications:
                        registed_research.publications = publication_recherche
                    if departement_recherche != 'None' and departement_recherche != registed_research.departement:
                        registed_research.departement = departement_recherche
                    registed_research.modify(registed_research.to_dict())
                else:
                    new_research = Research(intitule_recherche, etablissement_recherche, publication_recherche, departement_recherche, enseignant._id)
                    new_research.save()
            
        enseignant.modify(enseignant.to_dict())

    return render_template('modify-enseignant.html', research=registed_research, responsibility=registed_responsibility, filieres=all_filieres, departements=all_departements, enseignant=enseignant, user=current_user)

@views.route('/delete-enseignant', methods=['POST'])
@login_required
@role_required('doyen')
def delete_enseignant():
    enseignant_id = request.form.get('enseignant_id')
    enseignant = Enseignant.get_by_id(enseignant_id)
    
    modules = Module.get_all()
    if modules:
        for module in modules:
            if module.enseignant == enseignant._id:
                module.isAff = 0
                module.enseignant = None
                module.modify(module.to_dict())

    enseignant.delete()

    return redirect(url_for('views.enseignants'))

#departement

@views.route('/departements', methods=['GET', 'POST'])
@login_required
@role_required('doyen')
def departements():
    all_departements = Departement.get_all()

    return render_template('departement.html', all_departements=all_departements, user=current_user)

@views.route('/view_departement', methods=['GET','POST'])
@login_required
@role_required('doyen', 'ChefDep')
def view_departement():
    departement_id = request.args.get('data')
    departement = Departement.get_by_id(departement_id)

    enseignant_count = 0
    filiere_count = 0
    module_count = 0

    all_enseignants = Enseignant.get_all()
    for enseignant in all_enseignants:
        if enseignant.departement == departement._id:
            enseignant_count += 1

    all_filieres = Filiere.get_all()
    for filiere in all_filieres:
        if filiere.departement == departement._id:
            filiere_count += 1

    all_modules = Module.get_all()
    for module in all_modules:
        filiere_id = module.filiere
        filiere = Filiere.get_by_id(filiere_id)
        module.filiere_name = filiere.intitule
        if module.departement == departement._id:
            module_count += 1

    return render_template('view-departement.html', departement=departement, enseignant_count=enseignant_count, all_enseignants=all_enseignants, filiere_count=filiere_count, module_count=module_count, all_filieres=all_filieres, all_modules=all_modules, user=current_user)

@views.route('/ajout_departement', methods=['GET', 'POST'])
@login_required
@role_required('doyen')
def ajout_departement():
    if request.method == 'POST':
        intitule = request.form.get('intitule').upper()
        new_department = Departement(intitule)
        new_department.save()

    return render_template('ajout-departement.html', user=current_user)

@views.route('/modify-departement', methods=['GET','POST'])
@login_required
@role_required('doyen')
def modify_departement():
    departement_id = request.args.get('data')
    departement = Departement.get_by_id(departement_id)

    enseignants = Enseignant.get_all()
    filtered_enseignants = []
    registed_responsibility = {}
    if enseignants:
        for enseignant in enseignants:
            if enseignant.departement == departement._id:
                responsibility = Responsibility.get_by_enseignant(enseignant._id)
                if not responsibility or responsibility.type == 'ChefDep':
                    filtered_enseignants.append(enseignant)
                    registed_responsibility = responsibility

    if request.method == 'POST':
        intitule = request.form.get('intitule').upper()
        enseignant = ObjectId(request.form.get('enseignant'))
        if intitule and intitule != departement.intitule:
            departement.intitule = intitule
            departement.modify(departement.to_dict())
        if enseignant:
            date_debut_resp = request.form.get('date_debut_resp')
            date_fin_resp = request.form.get('date_fin_resp')
            if departement.get_chef() and departement.get_chef()._id != enseignant:
                new_responsibility = Responsibility('ChefDep', date_debut_resp, date_fin_resp, enseignant)
                new_responsibility.save()
                registed_responsibility.delete()

    return render_template('modify-departement.html', registed_responsibility=registed_responsibility, all_enseignants=filtered_enseignants, departement=departement, user=current_user)

@views.route('/delete-departement', methods=['POST'])
@login_required
@role_required('doyen')
def delete_departement():
    departement_id = request.form.get('departement_id')
    departement = Departement.get_by_id(departement_id)
    departement.delete()

    return redirect(url_for('views.departements'))

#filiere

@views.route('/filieres', methods=['GET', 'POST'])
@login_required
@role_required('doyen')
def filieres():
    all_filieres = Filiere.get_all()
    all_departements = Departement.get_all()

    for filiere in all_filieres:
        departement_id = filiere.departement
        departement = Departement.get_by_id(departement_id)
        filiere.departement_name = departement.intitule

    return render_template('filiere.html', all_filieres=all_filieres, all_departements=all_departements, user=current_user)

@views.route('/view_filiere', methods=['GET','POST'])
@login_required
@role_required('doyen', 'ChefDep')
def view_filiere():
    filiere_id = request.args.get('data')
    filiere = Filiere.get_by_id(filiere_id)

    departement_id = filiere.departement
    departement = Departement.get_by_id(departement_id)
    filiere.departement_name = departement.intitule

    module_count = 0
    all_modules = Module.get_all()
    for module in all_modules:
        departement_id = module.departement
        departement = Departement.get_by_id(departement_id)
        module.departement_name = departement.intitule
        if module.filiere == filiere._id:
            module_count += 1

    all_departements = Departement.get_all()

    return render_template('view-filiere.html', filiere=filiere, module_count=module_count, all_departements=all_departements, all_modules=all_modules, user=current_user)

@views.route('/ajout_filiere', methods=['GET', 'POST'])
@login_required
@role_required('doyen')
def ajout_filiere():
    all_departements = Departement.get_all()
    all_enseignants = Enseignant.get_all()

    if request.method == 'POST':
        filiere_intitule = request.form.get('filiere_intitule')
        filiere_type = request.form.get('filiere_type')
        filiere_departement = ObjectId(request.form.get('filiere_departement'))
        filiere_context = request.form.get('filiere_context')
        if filiere_type == 'None':
            flash('Type required.', category='error')
        elif filiere_departement == 'None':
            flash('Departement required', category='error')
        else:
            new_filiere = Filiere(filiere_intitule, filiere_type, filiere_departement, filiere_context)
            new_filiere.save()

    return render_template("ajout-filiere.html", all_enseignants=all_enseignants, all_departements=all_departements, user=current_user)

@views.route('/modify-filiere', methods=['GET','POST'])
@login_required
@role_required('doyen')
def modify_filiere():
    filiere_id = request.args.get('data')
    filiere = Filiere.get_by_id(filiere_id)

    all_departements = Departement.get_all()
    enseignants = Enseignant.get_all()

    filtered_enseignants = []
    registed_responsibility = {}

    if enseignants:
        for enseignant in enseignants:
            responsibility = Responsibility.get_by_enseignant(enseignant._id)
            if not responsibility or responsibility.type == 'ChefFil':
                filtered_enseignants.append(enseignant)
                registed_responsibility = responsibility

    if request.method == 'POST':
        intitule = request.form.get('filiere_intitule').upper()
        type = request.form.get('filiere_type')
        departement = ObjectId(request.form.get('filiere_departement'))
        context = request.form.get('filiere_context')
        enseignant = ObjectId(request.form.get('enseignant'))

        if type != 'None' and type != filiere.type :
            filiere.type = type
        if departement != 'None' and departement != filiere.departement:
            filiere.departement = departement
        if intitule and intitule != filiere.intitule:
            filiere.intitule = intitule
        if context and context != filiere.context:
            filiere.context = context
        if enseignant:
            date_debut_resp = request.form.get('date_debut_resp')
            date_fin_resp = request.form.get('date_fin_resp')
            if filiere.get_chef() and filiere.get_chef()._id != enseignant:
                new_responsibility = Responsibility('ChefFil', date_debut_resp, date_fin_resp, enseignant)
                new_responsibility.save()
                registed_responsibility.delete()
        
        filiere.modify(filiere.to_dict())

    return render_template('modify-filiere.html', all_enseignants=filtered_enseignants, registed_responsibility=registed_responsibility, filiere=filiere, all_departements=all_departements, user=current_user)

@views.route('/delete-filiere', methods=['POST'])
@login_required
@role_required('doyen')
def delete_filiere():
    filiere_id = request.form.get('filiere_id')
    filiere = Filiere.get_by_id(filiere_id)
    filiere.delete()

    return redirect(url_for('views.filieres'))

#module

@views.route('/modules', methods=['GET','POST'])
@login_required
@role_required('doyen')
def modules():
    all_filieres = Filiere.get_all()
    all_modules = Module.get_all()

    for module in all_modules:
        filiere_id = module.filiere
        filiere = Filiere.get_by_id(filiere_id)
        module.filiere_name = filiere.intitule

    return render_template('module.html', all_filieres=all_filieres, all_modules=all_modules, user=current_user)

@views.route('/modules_departement', methods=['GET','POST'])
@login_required
@role_required('ChefDep')
def modules_departement():
    chef_id = request.args.get('data')
    chef = Enseignant.get_by_id(chef_id)
    all_filieres = Filiere.get_all()

    if chef is None:
        flash('Cant get chef id.', category='error')
    all_modules = Module.get_all()
    filtered_modules = []

    for module in all_modules:
        filiere_id = module.filiere
        filiere = Filiere.get_by_id(filiere_id)
        module.filiere_name = filiere.intitule
        if module.departement == chef.departement:
            filtered_modules.append(module)

    no_modules_found = len(filtered_modules) == 0

    return render_template("module-departement.html", chef=chef, all_filieres=all_filieres, all_modules=filtered_modules, no_modules_found=no_modules_found, user=current_user)


@views.route('/view_module', methods=['GET', 'POST'])
@login_required
def view_module():
    module_id = request.args.get('data')
    module = Module.get_by_id(module_id)

    filiere_id = module.filiere
    filiere = Filiere.get_by_id(filiere_id)
    module.filiere_name = filiere.intitule

    departement_id = module.departement
    departement = Departement.get_by_id(departement_id)
    module.departement_name = departement.intitule

    volume = 0

    documents = Document.get_by_module(module_id)
    for document in documents:
        volume += int(document.volume)

    for document in documents:
        document.pourcentage = (int(document.volume)/volume)*100

    return render_template('view-module.html', volume=volume, documents=documents, module=module, user=current_user)

@views.route('/module-attente', methods=['GET','POST'])
@login_required
@role_required('doyen')
def module_attente():
    all_filieres = Filiere.get_all()
    all_modules = Module.get_all()

    filtered_modules = []

    for module in all_modules:
        departement_id = module.departement
        departement = Departement.get_by_id(departement_id)
        module.departement_name = departement.intitule
        if module.isAff == 1:
            filtered_modules.append(module)
        
    no_modules_found = len(filtered_modules) == 0

    return render_template('module-attente.html', no_modules_found=no_modules_found, modules=all_modules, filieres=all_filieres, user=current_user)

@views.route('/assigner-module', methods=['GET','POST'])
@login_required
@role_required('ChefDep')
def assigner_module():
    chef_id = request.args.get('data')
    chef = Enseignant.get_by_id(chef_id)

    all_filieres = Filiere.get_all()
    all_modules = Module.get_all()
    all_enseignants = Enseignant.get_all()

    filtered_modules = []
    filtered_enseignants = []

    for module in all_modules:
        filiere_id = module.filiere
        filiere = Filiere.get_by_id(filiere_id)
        module.filiere_name = filiere.intitule
        if chef and module.departement == chef.departement:
            filtered_modules.append(module)

    for enseignant in all_enseignants:
        if chef and enseignant.departement == chef.departement:
            filtered_enseignants.append(enseignant)

    
    no_enseignants_found = len(filtered_enseignants) == 0
    no_modules_found = len(filtered_modules) == 0

    if request.method == 'POST':
        selected_modules = request.form.getlist('module')
        selected_enseignant = ObjectId(request.form.get('enseignant'))

        if not selected_modules or not selected_enseignant:
            flash('Please select both a module and an enseignant.', category='error')
        else:
            for module_id in selected_modules:
                module = Module.get_by_id(ObjectId(module_id))
                module.enseignant = selected_enseignant
                module.isAff = 1
                module.modify(module.to_dict())
            
            flash('Module(s) successfully assigned to enseignant.', category='success')

    return render_template('assigner-module.html', all_enseignants=filtered_enseignants, all_modules=filtered_modules, no_modules_found=no_modules_found, no_enseignants_found=no_enseignants_found, filieres=all_filieres, chef=chef, user=current_user)

@views.route('/desassigner-module', methods=['POST'])
@login_required
@role_required('ChefDep','doyen')
def desassigner_module():
    module_id = request.form.get('module_id')
    module = Module.get_by_id(module_id)

    module.isAff = 0
    module.enseignant = None
    module.modify(module.to_dict())

    return Response(status=204) #ATTENTION: need a something to reload the page since redirecting causes problems

@views.route('/valider-module', methods=['POST'])
@login_required
@role_required('doyen')
def valider_module():
    all_filieres = Filiere.get_all()
    all_modules = Module.get_all()

    module_id = request.form.get('module_id')
    module = Module.get_by_id(module_id)

    module.isAff = 2
    module.modify(module.to_dict())

    return redirect(url_for('views.modules'))

@views.route('/refuser-module', methods=['POST'])
@login_required
@role_required('doyen')
def refuser_module():
    all_filieres = Filiere.get_all()
    all_modules = Module.get_all()

    module_id = request.form.get('module_id')
    module = Module.get_by_id(module_id)

    module.isAff = 0
    module.enseignant = None
    module.modify(module.to_dict())

    return redirect(url_for('views.modules'))

@views.route('/ajout_module', methods=['GET','POST'])
@login_required
@role_required('doyen')
def ajout_module():
    all_departements= Departement.get_all()
    all_filieres = Filiere.get_all() 

    if request.method == 'POST':
        code = request.form.get('module_code')
        intitule = request.form.get('module_intitule')
        departement = ObjectId(request.form.get('module_departement'))
        filiere = ObjectId(request.form.get('module_filiere'))
        semester = request.form.get('module_semester')
        type = request.form.get('module_type')
        credit = request.form.get('module_credit')
        langue = request.form.get('module_langue')
        mode = request.form.get('module_mode')
        objectifs = request.form.get('module_objectifs')
        description = request.form.get('module_description')
        if departement == 'None':
            flash('Departement required.', category='error')
        elif filiere == 'None':
            filiere = None
        elif int(semester) <= 0:
            flash('Enter a valid semester number.', category='error')
        elif type == 'None':
            flash('Type required.', category='error')
        elif int(credit) <= 0:
            flash('Enter a valid credit number.', category='error')
        elif not langue:
            flash('Langue required.', category='error')
        elif not mode:
            flash('Mode required', category='error')
        else:
            new_module = Module(code, intitule, departement, semester, type, credit, langue, mode, objectifs, description, 0, filiere)
            new_module.save()

    return render_template('ajout-module.html', all_departements=all_departements, all_filieres=all_filieres, user=current_user)

@views.route('/modify-module', methods=['GET','POST'])
@login_required
@role_required('doyen')
def modify_module():
    module_id = request.args.get('data')
    module = Module.get_by_id(module_id)

    all_departements= Departement.get_all()
    all_filieres = Filiere.get_all()

    if request.method == 'POST':
        code = request.form.get('module_code')
        intitule = request.form.get('module_intitule')
        departement = ObjectId(request.form.get('module_departement'))
        filiere = ObjectId(request.form.get('module_filiere'))
        semester = request.form.get('module_semester')
        type = request.form.get('module_type')
        credit = request.form.get('module_credit')
        langue = request.form.get('module_langue')
        mode = request.form.get('module_mode')
        enseignant = ObjectId(request.form.get('enseignant'))
        objectifs = request.form.get('module_objectifs')
        description = request.form.get('module_description')

        if departement != 'None' and departement != module.departement:
            module.departement = departement
        if filiere != 'None' and filiere != module.filiere:
            module.filiere = filiere
        if semester:
            if int(semester) <= 0:
                flash('Enter a valid semester number.', category='error')
            elif int(semester) != module.semester:
                module.semester = semester
        if type != 'None' and type != module.type:
            module.type = type
        if credit:
            if int(credit) <= 0:
                flash('Enter a valid credit number.', category='error')
            elif int(credit) != module.credit:
                module.credit = credit
        if langue:
            module.langue = langue
        if mode and mode != module.mode:
            module.mode = mode
        if code and code != module.code:
            module.code = code
        if intitule and module.intitule:
            module.intitule = intitule
        if objectifs and objectifs != module.objectifs:
            module.objectifs = objectifs
        if description and description != module.description:
            module.description = description
        
        module.modify(module.to_dict())

    return render_template('modify-module.html',module=module, all_filieres=all_filieres, all_departements=all_departements ,user=current_user)

@views.route('/delete-module', methods=['POST'])
@login_required
@role_required('doyen')
def delete_module():
    module_id = request.form.get('module_id')
    module = Module.get_by_id(module_id)
    module.delete()

    return redirect(url_for('views.modules'))

@views.route('/planifier', methods=['GET','POST'])
@login_required
@role_required('ChefDep')
def planifier():
    module_id = request.args.get('data')
    module = Module.get_by_id(module_id)

    documents = Document.get_by_module(module_id)

    if request.method == 'POST':
        title_cours = request.form.get('title_cours')
        contenu_cours = request.form.get('contenu_cours')
        volume_cours = request.form.get('volume_cours')

        title_td = request.form.get('title_td')
        contenu_td = request.form.get('contenu_td')
        volume_td = request.form.get('volume_td')

        title_tp = request.form.get('title_tp')
        contenu_tp = request.form.get('contenu_tp')
        volume_tp = request.form.get('volume_tp')

        def is_incomplete(section):
            return any(section) and not all(section)

        cours_section = [title_cours, contenu_cours, volume_cours]
        td_section = [title_td, contenu_td, volume_td]
        tp_section = [title_tp, contenu_tp, volume_tp]


        if is_incomplete(cours_section):
            flash('Incompleted course form.', category='error')
        if is_incomplete(td_section):
            flash('Incompleted TD form.', category='error')
        if is_incomplete(tp_section):
            flash('Incompleted TP form.', category='error')


        if documents:
            for document in documents:
                if document.type == 'cours':
                    if all(cours_section):
                        document.modify(document.to_dict())
                if document.type == 'td':
                    if all(td_section):
                        document.modify(document.to_dict())
                if document.type == 'tp':
                    if all(tp_section):
                        document.modify(document.to_dict())

        else:
            if all(cours_section):
                cours_document = Document('cours', title_cours, contenu_cours, volume_cours, module._id)
                cours_document.save()

            if all(td_section):
                td_document = Document('td', title_td, contenu_td, volume_td, module._id)
                td_document.save()

            if all(tp_section):
                tp_document = Document('tp', title_tp, contenu_tp, volume_tp, module._id)
                tp_document.save()

    return render_template('planifier.html', documents=documents, module=module, user=current_user)

@views.route('/home_doyen', methods=['GET','POST'])
@login_required
@role_required('doyen')
def home_doyen():
    return render_template("home-doyen.html", user=current_user)

@views.route('/home_cheDep', methods=['GET','POST'])
@login_required
@role_required('ChefDep')
def home_chefDep():
    return render_template("home-chefDep.html", user=current_user)