function toggleMoreFields0() {
    var responsibility = document.getElementById('responsibility');
    var dateDebutGroup = document.getElementById('date_debut_group');
    var dateFinGroup = document.getElementById('date_fin_group');
    var filiere = document.getElementById('filiere_associated')
    
    if (responsibility.value === 'None') {
        dateDebutGroup.style.display = 'none';
        dateFinGroup.style.display = 'none';
        filiere.style.display = 'none';
        document.getElementById('date_debut_resp').required = false;
        document.getElementById('date_fin_resp').required = false;
        document.getElementById('filiere_associated').required = false;
    }else if (responsibility.value == 'ChefFil'){
        dateDebutGroup.style.display = 'block';
        dateFinGroup.style.display = 'block';
        filiere.style.display = 'block';
        document.getElementById('date_debut_resp').required = true;
        document.getElementById('date_fin_resp').required = true;
        document.getElementById('filiere_associated').required = true;
    } else if(responsibility.value == 'ChefDep' || responsibility.checked){
        dateDebutGroup.style.display = 'block';
        dateFinGroup.style.display = 'block';
        filiere.style.display = 'none';
        document.getElementById('date_debut_resp').required = true;
        document.getElementById('date_fin_resp').required = true;
        document.getElementById('filiere_associated').required = false;
    }
}
function toggleMoreFields() {
    var recherche = document.getElementById('recherche').value;
    var intitule_recherche_group = document.getElementById('intitule_recherche_group');
    var etablissement_recherche_group = document.getElementById('etablissement_recherche_group');
    var publication_recherche_group = document.getElementById('publication_recherche_group');
    var departement_recherche_group = document.getElementById('departement_recherche_group');
    
    if (recherche === 'other') {
        intitule_recherche_group.style.display = 'block';
        etablissement_recherche_group.style.display = 'block';
        publication_recherche_group.style.display = 'block';
        departement_recherche_group.style.display = 'block';
        document.getElementById('intitule_recherche').required = true;
        document.getElementById('etablissement_recherche').required = true;
        document.getElementById('publication_recherche').required = true;
        document.getElementById('departement_recherche').required = true;
    } else {
        intitule_recherche_group.style.display = 'none';
        etablissement_recherche_group.style.display = 'none';
        publication_recherche_group.style.display = 'none';
        departement_recherche_group.style.display = 'none';
        document.getElementById('intitule_recherch').required = false;
        document.getElementById('etablissement_recherch').required = false;
        document.getElementById('publication_recherch').required = false;
        document.getElementById('departement_recherche').required = false;
    }
}
// Initial call to set the correct display state based on the initial value
window.onload = function() {
    toggleMoreFields0();
    toggleMoreFields();
}
function filterTableByDepartment() {
    var selectedDepartment = document.getElementById('departement').value;
    var rows = document.querySelectorAll('#enseignants-table-body tr[data-department]');
    rows.forEach(function(row) {
        if (selectedDepartment === 'All' || row.getAttribute('data-department') === selectedDepartment || selectedDepartment === 'None' ) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}
document.addEventListener('DOMContentLoaded', () => {
    const tabs = document.querySelectorAll('.tab_btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabs.forEach((tab, index) => {
        tab.addEventListener('click', () => {
            // Remove active class from all tabs and tab contents
            tabs.forEach(t => t.classList.remove('active'));
            tabContents.forEach(tc => tc.classList.remove('active'));

            // Add active class to the clicked tab and corresponding tab content
            tab.classList.add('active');
            tabContents[index].classList.add('active');
        });
    });
});
function filterTable(colIndex) {
    // Declare variables
    var input, filter, table, tr, td, i, txtValue;
    input = document.getElementById("search" + colIndex);
    filter = input.value.toUpperCase();
    table = document.getElementById("mytable");
    tr = table.getElementsByTagName("tr");

    // Loop through all table rows, except the first two header rows
    for (i = 2; i < tr.length; i++) {
        td = tr[i].getElementsByTagName("td")[colIndex];
        if (td) {
            txtValue = td.textContent || td.innerText;
            if (txtValue.toUpperCase().indexOf(filter) > -1) {
                tr[i].style.display = "";
            } else {
                tr[i].style.display = "none";
            }
        }       
    }
}
function dismissAlert(button) {
    var alert = document.getElementById('alert');
    alert.classList.add('fade');
  setTimeout(function() {
    alert.remove();
  }, 500); // Fade out duration in milliseconds
}
function generatePassword(event) {
    event.preventDefault();
    fetch('/generate_password')
        .then(response => response.json())
        .then(data => {
            document.getElementById('password').value = data.password;
        })
        .catch(error => console.error('Error:', error));
}
document.addEventListener('DOMContentLoaded', function() {
    const generatePasswordLink = document.getElementById('generate-password-link');
    if (generatePasswordLink) {
        generatePasswordLink.addEventListener('click', generatePassword);
    }
});
