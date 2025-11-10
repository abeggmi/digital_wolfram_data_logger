var parameterDataArray=[] // data container for parameter information

document.getElementById('btnSaveSpec').addEventListener('click', saveSpecification); // button events
document.getElementById('btnLoadSpec').addEventListener('click', loadSpecification);


class ParameterData{
    constructor(index, activated, name, expected_value, required_precision){
        this.index = index
        this.activated = activated
        this.name = name
        this.expected_value = expected_value
        this.required_precision = required_precision
    }
 }

socket = socket_connect()

// Function to be called when the page loads
window.onload = function() {
    socket.emit('load_specifications_page', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        }
    })

    console.log("Specifications Page Loaded")
    get_parameter_info();         // get parameter information from server
    fetchAvailableTomlFiles(); // fetch available toml files from server
};

// get current parameter information from server
function get_parameter_info(){
    socket.emit('get_parameter_info', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log("Parameter raw data", response)

            // fill table with parameter specification information
            parameterDataArray = [] // reset parameter data array
            response.parameters.forEach((parameter)=> parameterDataArray.push(
                new ParameterData(
                    parameter.parameter_index,
                    parameter.active,
                    parameter.name,
                    parameter.expected_value,
                    parameter.required_precision
                )
            ));
            console.log("Parameter Data Array",parameterDataArray)

            loadParameters()
        }

    })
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
        activated = document.getElementById(`activated${index}`).checked;
        if (activated==true){
            activated = 1;
        }else{
            activated = 0;
        }
        // Generate the line for TOML format
        const line = `[[parameter]]\nindex = ${parameter.index}\nactive = ${activated}\nname = "${name}"\nexpected_value = "${expected_value}"\nrequired_precision = ${required_precision}\n\n`;
        specLines += line;
    });

    // send generated toml string to server where it will be saved as specName.toml
    var specName = $('#specName').val();
    socket.emit('set_spec', { spec: specLines, specName: specName }, (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log(response)
        }
    })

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

        socket.emit('load_spec', selectedSpecFile, (response) => {
            if (response.error) {
                console.error('Error from server:', response.error);
                alert(response.error);
            } else {
                console.log(response)
                get_parameter_info()
            }
        })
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
        let unit_text = ''
        if (parameter.name.toLowerCase().includes('voltage')){
            unit_text = 'V'
        } else if (parameter.name.toLowerCase().includes('current')) {
            unit_text = 'A'
        } else if (parameter.name.toLowerCase().includes('time')) {
            unit_text = 's'
        } else if (parameter.name.toLowerCase().includes('velocity')) {
            unit_text = 'm / s'
        }
        

        row.innerHTML = `
            <td>${parameter.index}</td>
            <td><input type="checkbox" id="activated${index}" ${parameter.activated ? 'checked' : ''}></td> <!-- Checkbox for Activation -->
            <td><input type="text" id="name${index}" value="${parameter.name}" readonly></td>
            <td class="labelled-td"><input type="text" id="value${index}" value="${parameter.expected_value}" required></td>
            <td class="unit-label-td"><p>${unit_text}</p></td>
            <td class="labelled-td"><input type="text" id="precision${index}" value="${parameter.required_precision}" required></td>
            <td class="unit-label-td"><p>${unit_text}</p></td>
        `;

        parametersTbody.appendChild(row);
        
        document.getElementById(`activated${index}`).addEventListener('change', handleInputChange);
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
        document.getElementById(`activated${index}`).classList.remove('changed');
    });
}

// fetch available toml files (names) from server
function fetchAvailableTomlFiles() {
    socket.emit('get_toml_spec_files', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            // Update the options in the file input dropdown
            var fileInput = document.getElementById('selectSpecFile');
            response.available_files.forEach(function(file) {
                var option = document.createElement('option');
                option.value = file;
                option.text = file;
                fileInput.add(option);
            });
        }
    })
}
