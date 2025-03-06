var parameterDataArray=[] // data container for parameter information

document.getElementById('btnSaveSpec').addEventListener('click', saveSpecification); // button events
document.getElementById('btnLoadSpec').addEventListener('click', loadSpecification);


class ParameterData{
    constructor(index, name, expected_value, required_precision){
        this.index = index
        this.name = name
        this.expected_value = expected_value
        this.required_precision = required_precision
    }
 }

// Function to be called when the page loads
window.onload = function() {

    console.log("Specifications Page Loaded")
    get_parameter_info();         // get parameter information from server
    fetchAvailableTomlFiles(); // fetch available toml files from server
};

// get current parameter information from server
function get_parameter_info(){
    fetch('/get_parameter_info')
    .then(response => response.json())
    .then(data => {

        // fill table with parameter specification information
        parameterDataArray = []; // reset parameter data array
        data.parameters.forEach((parameter)=> parameterDataArray.push(
			new ParameterData(
				parameter.parameter_index,
				parameter.name,
				parameter.expected_value,
				parameter.required_precision
			)
		));
        console.log("Parameter Data Array",parameterDataArray);

        loadParameters();
    })
    .catch(error => {
        console.error('Error fetching data:', error);
    });
}

// reset parameter configuration information table
function clearTable() {
    const parametersTbody = document.querySelector('#parameters tbody');
    parametersTbody.innerHTML = ''; // Clear all rows
}

// save specification as toml file on server
function saveSpecification() {
	let specLines = '';

parameterDataArray.forEach((parameter, index) => {
	const name = document.getElementById(`name${index}`).value;
	const expected_value = document.getElementById(`value${index}`).value;
	const required_precision = document.getElementById(`precision${index}`).value;
	// Generate the line for TOML format
	const line = `[[parameter]]\nindex = ${parameter.index}\nname = "${name}"\nexpected_value = "${expected_value}"\nrequired_precision = ${required_precision}\n\n`;
	specLines += line;
});

// send generated toml string to server where it will be saved as specName.toml
var specName = $('#specName').val();
$.ajax({
	type: 'POST',
	url: '/set_spec',
	data: { spec: specLines, specName: specName },
	success: function(response) {
			console.log(response);

	},
	error: function(error) {
			console.error('Error:', error);
	}
});

// Reset the background colors --> indicates that changes where saved
resetBackgroundColors();

}

// load specification from server
function loadSpecification(){
	var selectedIndex = document.getElementById('selectSpecFile').selectedIndex;
	console.log("Selected Index", selectedIndex);
	if (selectedIndex >0){
		var selectedSpecFile = document.getElementById('selectSpecFile').value;
		console.log("Selected Spec File", selectedSpecFile);

		$.ajax({
		type: 'POST',
		url: '/load_spec',
		data: { specFileName: selectedSpecFile },
		success: function(response) {
				console.log(response);
				get_parameter_info();
		},
		error: function(error) {
				console.error('Error:', error);
		}
	});
	}else{
		console.log("No Spec File Selected");
		alert("No File selected!");
		return;
	}
}

// Load the parameters into the table
function loadParameters() {
    clearTable();
    console.log("Loading Parameters")
    const parametersTbody = document.querySelector('#parameters tbody');

    parameterDataArray.forEach((parameter, index) => {
        const row = document.createElement('tr');

        row.innerHTML = `
            <td>${parameter.index}</td>
            <td><input type="text" id="name${index}" value="${parameter.name}" readonly></td>
            <td><input type="text" id="value${index}" value="${parameter.expected_value}" required></td>
            <td><input type="text" id="precision${index}" value="${parameter.required_precision}" required></td>
        `;

        parametersTbody.appendChild(row);

        document.getElementById(`name${index}`).addEventListener('input', handleInputChange);
        document.getElementById(`value${index}`).addEventListener('input', handleInputChange);
        document.getElementById(`precision${index}`).addEventListener('input', handleInputChange);

    });
}

// Function to handle input changes and change background color 
function handleInputChange(event) {
    // event.target.style.backgroundColor = 'lightcoral';  // Set to light red
    console.log("input changed")
    event.target.classList.add('changed')
    // check if event is from checkbox
    if (event.target.type == 'checkbox'){
        console.log("Checkbox changed")
        // get id of checkbox
        var id = event.target.id;
        // chose background color fo checkbox
        
        checkbox = document.getElementById(id)
        checkbox.style.backgroundColor = 'lightcoral';
    }
    
}

// Function to reset the background color to its original state after saving the specification
function resetBackgroundColors() {
    parameterDataArray.forEach((_, index) => {
        document.getElementById(`name${index}`).classList.remove('changed');
        document.getElementById(`value${index}`).classList.remove('changed');
        document.getElementById(`precision${index}`).classList.remove('changed');
    });
}

// fetch available toml files (names) from server
function fetchAvailableTomlFiles() {
    fetch('/get_toml_spec_files')
    .then(function(response) {
        return response.json();
    })
    .then(function(data) {
        // Update the options in the file input dropdown
        var fileInput = document.getElementById('selectSpecFile');
        data.available_files.forEach(function(file) {
            var option = document.createElement('option');
            option.value = file;
            option.text = file;
            fileInput.add(option);
        });
    })
    .catch(function(error) {
        console.error('Error fetching available files:', error);
    });
   
}
