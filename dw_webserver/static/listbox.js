// Function to move selected options from source to destination select element
// Optionally sorts the options in the destination select if 'ordenar' parameter is true
// Updates the input field with the selected values
var add = function (source, destination, sort, input) {
    var selectedIndices = new Array();
	var selectedValues = new Array();
    var dataIndex = 0;

    var sourceSelect = document.getElementById(source);
    var destinationSelect = document.getElementById(destination);
	
    var length = sourceSelect.length;

    for (var i = 0; i < length; i++) {
        if (sourceSelect.options[i].selected) {
            selectedIndices.push(i);
			selectedValues.push(sourceSelect.options[i].value);
        }
    }

	console.log(selectedValues);

	var postData = {
        selectedValues: selectedValues
    };

	// Make a POST request to your Flask server
    fetch('/copy_files', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(postData),
    })
    .then(response => response.json())
    .then(data => {
        // Handle the response from the server if needed
        //console.log('Server response:', data);
		if (data.error) {
			console.error('Error from server:', data.error);
			alert(data.error);

		}

		if (data.message) {
			console.log('Message from server:', data.message);

			//update options with data.message of destination 
			var optionData = data.message;

			console.log('OpitionData:', optionData);

			// Clear the destination select
			//destinationSelect.innerHTML = "";

			// get options of destination first and append them
			console.log('Options of destination:', destinationSelect.options);
			
			console.log('destinationSelect:', destinationSelect);

			// Add options to the destination select
			for (var i = 0; i < optionData.length; i++) {
				var newOption = new Option(optionData[i],i, "", "");
				console.log('New optionData[i][0]:', optionData[i][0]);
				console.log('New optionData[i][0]:', optionData[i][0]);
				//destinationSelect.options.append(newOption);
				
				destinationSelect.add(newOption);
			}
			
		}
		
    })
    .catch(error => {
        console.error('Error sending data to server:', error);

    });

	// unselect all selected items
	for (var i = 0; i < selectedIndices.length; i++) {
		sourceSelect.options[selectedIndices[i]].selected = false;
	}


    // selectedIndices.reverse();

    // for (var i = 0; i < selectedIndices.length; i++) {
    //     var optionClone = sourceSelect.options[selectedIndices[i]].cloneNode(true);
    //     sourceSelect.remove(selectedIndices[i]);
    //     destinationSelect.add(optionClone);
    // }

    // // Check if sorting of options is needed
    // if (sort) {
    //     var optionData = new Array();
    //     var destinationOptions = document.getElementById(destination).options;

    //     for (var i = 0; i < destinationOptions.length; i++) {
    //         optionData[i] = new Array();
    //         optionData[i][0] = destinationOptions[i].text;
    //         optionData[i][1] = destinationOptions[i].value;
    //     }

    //     // Clear the destination select
    //     document.getElementById(destination).innerHTML = "";

    //     optionData.sort();

    //     // Add sorted options to the destination select
    //     for (var i = 0; i < optionData.length; i++) {
    //         var newOption = new Option(optionData[i][0], optionData[i][1], "", "");
    //         document.getElementById(destination).add(newOption);
    //     }

    // } else {
    //     // Reverse the order of options
    //     var optionData = new Array();
    //     var destinationOptions = document.getElementById(destination).options;

    //     for (var i = 0; i < destinationOptions.length; i++) {
    //         optionData[i] = new Array();
    //         optionData[i][0] = destinationOptions[i].text;
    //         optionData[i][1] = destinationOptions[i].value;
    //     }

    //     // Clear the destination select
    //     document.getElementById(destination).innerHTML = "";

    //     optionData.reverse();

    //     // Add reversed options to the destination select
    //     for (var i = 0; i < optionData.length; i++) {
    //         var newOption = new Option(optionData[i][0], optionData[i][1], "", "");
    //         document.getElementById(destination).add(newOption);
    //     }
    // }

    // // Clear the selection in both source and destination selects
    // sourceSelect.selectedIndex = -1;
    // destinationSelect.selectedIndex = -1;

    // // Place the selected values in the desired location
    // if (!sort)
    //     getJoinValues(destination, input);
    // else
    //     getJoinValues(source, input);
}

// Function to move all options from source to destination select element
// Optionally sorts the options in the destination select if 'sort' parameter is true
// Updates the input field with the selected values
var add_all = function (source, destination, sort, input) {
    var data = new Array();

    var sourceSelect = document.getElementById(source);
    var destinationSelect = document.getElementById(destination);

    var length = sourceSelect.length;

    for (var i = 0; i < length; i++) {
        var selectedOption = sourceSelect.options[i];

        data[i] = new Array();
        data[i][0] = i;
        data[i][1] = selectedOption;
    }

    // Decode the array and add options to the destination select
    for (var i = 0; i < data.length; i++) {
        var index = data[i][0];
        var option = data[i][1];

        sourceSelect.remove(index);
        destinationSelect.add(option);
    }

    // Check if sorting of options is needed
    if (sort) {
        var optionData = new Array();
        var destinationOptions = document.getElementById(destination).options;

        for (var i = 0; i < destinationOptions.length; i++) {
            optionData[i] = new Array();
            optionData[i][0] = destinationOptions[i].text;
            optionData[i][1] = destinationOptions[i].value;
        }

        // Clear the destination select
        document.getElementById(destination).innerHTML = "";

        optionData.sort();

        // Add sorted options to the destination select
        for (var i = 0; i < optionData.length; i++) {
            var newOption = new Option(optionData[i][0], optionData[i][1], "", "");
            document.getElementById(destination).add(newOption);
        }
    }

    // Clear the selection in both source and destination selects
    sourceSelect.selectedIndex = -1;
    destinationSelect.selectedIndex = -1;

    // Place the selected values in the desired location
    if (!sort)
        getJoinValues(destination, input);
    else
        getJoinValues(source, input);
}

// Function to traverse and join the values of selected options in the specified select element
var getJoinValues = function (id, input) {
    var select = document.getElementById(id);
    var values = "";

    for (var i = 0; i < select.length; i++) {
        if (i == 0) {
            values = select.options[i].value;
        } else {
            values += "," + select.options[i].value;
        }
    }

    document.getElementById(input).value = values;
}
