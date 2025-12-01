
var channelDataArray=[] // data container for channel information
var weld_mode = 0;      // weld mode variable: 0 = normal mode, 1 = orbital mode
var recipe_nr = 1;
var axisDataArray = []  // data container for axis information

document.getElementById('btnSaveConfig').addEventListener('click', saveConfiguration); // button events
document.getElementById('btnSaveConfigAxis').addEventListener('click', saveConfigurationAxis); // button events
document.getElementById('btnLoadConfig').addEventListener('click', loadConfig);

socket = socket_connect()

// Function to be called when the page loads
window.onload = function() {
    socket.emit('load_settings_page', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            let recipe_selection = document.getElementById('spectrometer-settings')
            recipe_selection.innerHTML = ''
            response.message.spectrometer_recipes.forEach(recipe => {
                let option = document.createElement('option')
                option.value = recipe.index
                option.textContent = recipe.name
                recipe_selection.appendChild(option)
            });
            recipe_selection.value=recipe_nr
        }
    })

    console.log("Settings Page Loaded")
    get_channel_info();         // get channel information from server
    fetchAvailableTomlFiles(); // fetch available toml files from server
    get_plot_settings().then(axis_data => {        // get plot settings from server
        axisDataArray = axis_data
        createAxesTable()
    });
};

socket.on('update_device_info', function(msg){
    console.log("Update device info: ", msg)
    let recipe_nr = msg.params.recipe_nr
    console.log("Set spectrometer recipe: ", recipe_nr)
    document.getElementById("spectrometer-settings").value = recipe_nr
    document.getElementById("spectrometer-settings-debug").value = recipe_nr

    document.getElementById("spectrometer-settings").disabled = false
    document.getElementById("spectrometer-settings-debug").disabled = false

    let voltage_channel_index = msg.params.voltage_channel_index
    let current_channel_index = msg.params.current_channel_index

    document.getElementById('vc-settings-voltage-channel').value = voltage_channel_index
    document.getElementById('vc-settings-current-channel').value = current_channel_index
})


// get current channel information from server
function get_channel_info(){
    socket.emit('get_channel_info', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log("Channel Data: ", response)
            weld_mode = response.weld_mode

            // set the weld mode select to the current mode
            // write weld mode
            if (weld_mode == '0'){
                console.log("normal mode");
            }else if (weld_mode =='1'){
                console.log("orbital mode");
            }
            document.getElementById("weldMode").selectedIndex =weld_mode;

            // fill table with channel configuration information
            channelDataArray = []; // reset channel response array
            response.channels.forEach(
                (channel)=> channelDataArray.push(
                    new ChannelData(
                        channel.channel_index,
                        channel.name,
                        channel.signal_type,
                        channel.range_lower,
                        channel.range_upper,
                        channel.scale,
                        channel.offset,
                        channel.fs,
                        channel.resample_factor,
                        channel.active,
                        channel.axis
                    )
                )
            );
            console.log("Channel Data Array",channelDataArray);

            loadChannels();
        }
    })
}

// callback function for weld mode select
function weldModeSelect() {
    var weld_mode = document.getElementById('weldMode').value;
    
    console.log("Weld Mode Select", weld_mode);
    
    socket.emit('weld_mode_select', weld_mode, (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log(response)
            get_channel_info();   // update channel configuration information since there are two templates, one for normal mode and one for orbital mode
        }
    })
}

function set_spectrometer_recipe(spectrometer_setting){
    document.getElementById("spectrometer-settings").disabled = true
    document.getElementById("spectrometer-settings-debug").disabled = true
    console.log("Spectrometer Settings set: ", spectrometer_setting)
    socket.emit('spectrometer_settings_select', spectrometer_setting, (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log("Waiting for spectrometer response.")
        }
    })
}

function spectrometerSettingsSelect() {
    let spectrometer_setting = document.getElementById('spectrometer-settings').value

    set_spectrometer_recipe(spectrometer_setting)
}

function spectrometerSettingsInput() {
    let settings_input = document.getElementById('spectrometer-settings-debug').value
    //set_spectrometer_recipe(settings_input)  // debug input disabled, output only!
}

function vc_settings_change() {
    let voltage_channel_index = document.getElementById('vc-settings-voltage-channel').value
    let current_channel_index = document.getElementById('vc-settings-current-channel').value
    console.log(voltage_channel_index, current_channel_index)
    socket.emit('vc_settings_change', {'voltage_channel_index': voltage_channel_index, 'current_channel_index': current_channel_index})
}

// reset channel configuration information table
function clearTable() {
    const channelsTbody = document.querySelector('#channels tbody');
    channelsTbody.innerHTML = ''; // Clear all rows
}

function createAxesTable(){
    console.log("Creating Axes Table")
    const channelsTbody = document.querySelector('#axes tbody');

    console.log("Expected contents: ",axisDataArray)

    axisDataArray.forEach((axis,index) => {
        const row = document.createElement('tr');

        row.innerHTML = `
            <td>${index}</td>
            <td><input type="checkbox" id="axisActivated${index}" ${axis.activated ? 'checked' : ''}></td> <!-- Checkbox for Activation -->
            <td><input type="text" id="axisName${index}" value="${axis.name}" required></td>
            <td><input type="text" id="axisRangeLower${index}" value="${axis.range_lower}" required></td>
            <td><input type="text" id="axisRangeUpper${index}" value="${axis.range_upper}" required></td>

        `;

        channelsTbody.appendChild(row);

        document.getElementById(`axisName${index}`).addEventListener('input', handleInputChange);
        document.getElementById(`axisRangeLower${index}`).addEventListener('input', handleInputChange);
        document.getElementById(`axisRangeUpper${index}`).addEventListener('input', handleInputChange);
        document.getElementById(`axisActivated${index}`).addEventListener('change', handleInputChange);

    });
}

// Load the channels into the table
function loadChannels() {
    clearTable();
    console.log("Loading Channels")
    const channelsTbody = document.querySelector('#channels tbody');

    channelDataArray.forEach((channel, index) => {
        const row = document.createElement('tr');

        row.innerHTML = `
            <td>${channel.index}</td>
            <td><input type="checkbox" id="activated${index}" ${channel.active ? 'checked' : ''}></td> <!-- Checkbox for Activation -->
            <td><input type="text" id="name${index}" value="${channel.name}" required></td>
            <td><input type="text" id="signalType${index}" value="${channel.signal_type}" readonly></td>
            <td><input type="text" id="rangeLower${index}" value="${channel.range_lower}" readonly></td>
            <td><input type="text" id="rangeUpper${index}" value="${channel.range_upper}" readonly></td>
            <td><input type="text" id="scale${index}" value="${channel.scale}" required></td>
            <td><input type="text" id="offset${index}" value="${channel.offset}" required></td>
            <td><input type="text" id="fs${index}" value="${channel.fs}" required></td>
            <td><input type="number" id="resampleFactor${index}" value="${channel.resample_factor}"></td>
            <td>
                <select id="axisIndex${index}">
                    <option value="0" ${channel.axis === 0 ? 'selected' : ''}>0</option>
                    <option value="1" ${channel.axis === 1 ? 'selected' : ''}>1</option>
                    <option value="2" ${channel.axis === 2 ? 'selected' : ''}>2</option>
                    <option value="3" ${channel.axis === 3 ? 'selected' : ''}>3</option>
                </select>
            </td>

        `

        channelsTbody.appendChild(row)

        document.getElementById(`name${index}`).addEventListener('input', handleInputChange)
        document.getElementById(`scale${index}`).addEventListener('input', handleInputChange)
        document.getElementById(`offset${index}`).addEventListener('input', handleInputChange)
        document.getElementById(`fs${index}`).addEventListener('change', handleInputChange)
        document.getElementById(`activated${index}`).addEventListener('change', handleInputChange)
        document.getElementById(`resampleFactor${index}`).addEventListener('change', handleInputChange)
        document.getElementById(`axisIndex${index}`).addEventListener('change', handleInputChange)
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

// Function to reset the background color to its original state after saving the configuration
function resetBackgroundColors() {
    channelDataArray.forEach((_, index) => {
        document.getElementById(`name${index}`).classList.remove('changed');
        document.getElementById(`scale${index}`).classList.remove('changed');
        document.getElementById(`offset${index}`).classList.remove('changed');
        document.getElementById(`axisIndex${index}`).classList.remove('changed');
        document.getElementById(`activated${index}`).classList.remove('changed');
        checkbox = document.getElementById(`activated${index}`)
        // check if checkbox is checked
        if (checkbox.checked){
            checkbox.style.backgroundColor = "#097479";
        }else{
            checkbox.style.backgroundColor='lightgray';
        }
    });
}

// Function to reset the background color to its original state after saving the configuration
function resetBackgroundColorsAxes() {
    axisDataArray.forEach((_, index) => {
        document.getElementById(`axisName${index}`).classList.remove('changed');
        document.getElementById(`axisRangeUpper${index}`).classList.remove('changed');
        document.getElementById(`axisRangeLower${index}`).classList.remove('changed');
        document.getElementById(`axisActivated${index}`).classList.remove('changed');
        checkbox = document.getElementById(`axisActivated${index}`)
        // check if checkbox is checked
        if (checkbox.checked){
            checkbox.style.backgroundColor = "#097479";
        }else{
            checkbox.style.backgroundColor='lightgray';
        }
    });
}

// save configuration as toml file on server
function saveConfigurationAxis() {
    let configLines = '';

    axisDataArray.forEach((axis, index) => {
        const name = document.getElementById(`axisName${index}`).value;
        const rangeLower = document.getElementById(`axisRangeLower${index}`).value;
        const rangeUpper = document.getElementById(`axisRangeUpper${index}`).value;
        activated = document.getElementById(`axisActivated${index}`).checked;
        if (activated==true){
            activated = 1;
        }else{
            activated = 0;
        }
        // Generate the line for TOML format
        const line = `[[axis]]\nindex = ${index}\nname = "${name}"\nrange_lower = ${rangeLower}\nrange_upper = ${rangeUpper} \nactive = ${activated}\n\n`;
        configLines += line;
    });

    // send generated toml string to server where it will be saved as configName.toml
    socket.emit('set_config_axes', configLines, (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log(response)
        }
    })

    // Reset the background colors --> indicates that changes where saved
    resetBackgroundColorsAxes();

}

// save configuration as toml file on server
function saveConfiguration() {
        let configLines = '';

    channelDataArray.forEach((channel, index) => {
        const name = document.getElementById(`name${index}`).value;
        const signalType = document.getElementById(`signalType${index}`).value;
        const rangeLower = document.getElementById(`rangeLower${index}`).value;
        const rangeUpper = document.getElementById(`rangeUpper${index}`).value;
        const scale = document.getElementById(`scale${index}`).value;
        const offset = document.getElementById(`offset${index}`).value;
        const fs = document.getElementById(`fs${index}`).value;
        const resampleFactor = document.getElementById(`resampleFactor${index}`).value;
        activated = document.getElementById(`activated${index}`).checked;
        if (activated==true){
            activated = 1;
        }else{
            activated = 0;
        }
        const axisNr = document.getElementById(`axisIndex${index}`).value;
        console.log("axis nr: ", axisNr);
        // Generate the line for TOML format
        const line = `[[channel]]\nindex = ${channel.index}\nname = "${name}"\nsignal_type = "${signalType}"\nrange_lower = ${rangeLower}\nrange_upper = ${rangeUpper}\nscale = ${scale}\noffset = ${offset}\nfs = ${fs}\nresample_factor = ${resampleFactor}\nactive = ${activated}\naxis = ${axisNr}\n\n`;
        configLines += line;
    });



    
    // send generated toml string to server where it will be saved as configName.toml
    let configName = document.getElementById('configName').value
    console.log(configName)
    socket.emit('set_config', configLines, configName, (response) => {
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

// load configuration from server
function loadConfig(){
    var selectedIndex = document.getElementById('selectConfigFile').selectedIndex;
    console.log("Selected Index", selectedIndex);
    if (selectedIndex >0){
        var selectedConfigFile = document.getElementById('selectConfigFile').value;
        console.log("Selected Config File", selectedConfigFile);

        socket.emit('load_config', { configFileName: selectedConfigFile}, (response) => {
            if (response.error) {
                console.error('Error from server:', response.error);
                alert(response.error);
            } else {
                console.log(response)
                get_channel_info();
            }
        })
    }else{
        console.log("No Config File Selected");
        alert("No File selected!");
        return;
    }
}


// fetch available toml files (names) from server
function fetchAvailableTomlFiles() {
    socket.emit('get_toml_files', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log(response)
            // Update the options in the file input dropdown
            var fileInput = document.getElementById('selectConfigFile')
            response.available_files.forEach(function(file) {
                var option = document.createElement('option')
                option.value = file
                option.text = file
                fileInput.add(option)
            })
        }
    })
   
}

