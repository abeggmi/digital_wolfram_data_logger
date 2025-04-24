
var channelDataArray=[] // data container for channel information
var weld_mode = 0;      // weld mode variable: 0 = normal mode, 1 = orbital mode
var axisDataArray = []  // data container for axis information

document.getElementById('btnSaveConfig').addEventListener('click', saveConfiguration); // button events
document.getElementById('btnSaveConfigAxis').addEventListener('click', saveConfigurationAxis); // button events
document.getElementById('btnLoadConfig').addEventListener('click', loadConfig);


class ChannelData{
    constructor(index, name, signal_type, range_lower, range_upper, scale, offset, fs, resample_factor, active,axis){
        this.index = index
        this.name = name
        this.signal_type = signal_type
        this.range_lower = range_lower
        this.range_upper = range_upper
        this.scale = scale
        this.offset = offset
        this.fs = fs
        this.resample_factor = resample_factor
        this.activated = active
        this.axis = axis
    }
 }

 class AxisData{
    constructor(index, name,  range_lower, range_upper, active){
        this.name = name
        this.range_lower = range_lower
        this.range_upper = range_upper
        this.activated = active
    }
 }

// Function to be called when the page loads
window.onload = function() {

    console.log("Settings Page Loaded")
    get_channel_info();         // get channel information from server
    fetchAvailableTomlFiles(); // fetch available toml files from server
    get_plot_settings();        // get plot settings from server
    get_spectrometer_settings();
 

    
};

function get_plot_settings(){
    fetch('/get_plot_settings')
    .then(response => response.json())
    .then(data => {
        console.log("Plot Settings",data);
        data.message.axis.forEach((axis)=> axisDataArray.push(new AxisData(axis.index,axis.name,axis.range_lower,axis.range_upper,axis.active)));
        console.log("Axis Data Array",axisDataArray);
        createAxesTable();
        
    })
    .catch(error => {
        console.error('Error fetching data:', error);
    });
}

function get_spectrometer_settings(){
    fetch('/get_spectrometer_settings')
    .then(response => response.json())
    .then(data => {
        console.log("Spectrometer settings update: ", data)
        if (data.message > 0){
            document.getElementById("spectrometer-settings").value = data.message
            document.getElementById("spectrometer-settings-debug").value = data.message
            return data.message
        } else {
            console.log("Invalid Spectrometer index: ", data.message)
        }
    })
    return 0
}


// get current channel information from server
function get_channel_info(){
    fetch('/get_channel_info')
    .then(response => response.json())
    .then(data => {

        weld_mode = data.weld_mode

        // set the weld mode select to the current mode
        // write weld mode
        if (weld_mode == '0'){
            console.log("normal mode");
        }else if (weld_mode =='1'){
            console.log("orbital mode");
        }
        document.getElementById("weldMode").selectedIndex =weld_mode;

        // fill table with channel configuration information
        channelDataArray = []; // reset channel data array
        data.channels.forEach((channel)=> channelDataArray.push(new ChannelData(channel.channel_index,channel.name,channel.signal_type,channel.range_lower,channel.range_upper,channel.scale,channel.offset,channel.fs,channel.resample_factor, channel.active,channel.axis)));
        console.log("Channel Data Array",channelDataArray);

        loadChannels();
    })
    .catch(error => {
        console.error('Error fetching data:', error);
    });
}

// callback function for weld mode select
function weldModeSelect() {
    var selectedMode = document.getElementById('weldMode').value;
    
    console.log("Weld Mode Select", selectedMode);
    
    $.ajax({
      type: 'POST',
      url: '/weld_mode_select',
      data: { textfield: selectedMode },
      success: function(response) {
          console.log(response);
          get_channel_info();   // update channel configuration information since there are two templates, one for normal mode and one for orbital mode

      },
      error: function(error) {
          console.error('Error:', error);
      }
    });
}

function spectrometerSettingsSelect() {
    let selectedSetting = document.getElementById('spectrometer-settings').value

    console.log("Spectrometer Settings set: ", selectedSetting)

    $.ajax({
        type: 'POST',
        url: '/spectrometer_settings_select',
        data: { textfield: selectedSetting },
        success: function(response) {
            console.log(response);
        },
        error: function(error) {
            console.error('Error:', error);
        }
      }).then(() => {
        new_index = get_spectrometer_settings();
        if(new_index != selectedSetting){
            console.log("Setting Spectrometer secipe failed!")
        } else {
            console.log("Setting Spectrometer secipe successful!")
        }
      });
}

function spectrometerSettingsInput() {
    let settings_input = document.getElementById('spectrometer-settings-debug').value

    console.log("Spectrometer Settings set: ", settings_input)

    $.ajax({
        type: 'POST',
        url: '/spectrometer_settings_select',
        data: { textfield: settings_input },
        success: function(response) {
            console.log(response);
        },
        error: function(error) {
            console.error('Error:', error);
        }
      }).then(() => {
        new_index = get_spectrometer_settings();
        if(new_index != settings_input){
            console.log("Setting Spectrometer secipe failed!")
        } else {
            console.log("Setting Spectrometer secipe successful!")
        }
      });
}

// reset channel configuration information table
function clearTable() {
    const channelsTbody = document.querySelector('#channels tbody');
    channelsTbody.innerHTML = ''; // Clear all rows
}

function createAxesTable(){
    console.log("Creating Axes Table")
    const channelsTbody = document.querySelector('#axes tbody');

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
            <td><input type="checkbox" id="activated${index}" ${channel.activated ? 'checked' : ''}></td> <!-- Checkbox for Activation -->
            <td><input type="text" id="name${index}" value="${channel.name}" required></td>
            <td><input type="text" id="signalType${index}" value="${channel.signal_type}" readonly></td>
            <td><input type="text" id="rangeLower${index}" value="${channel.range_lower}" readonly></td>
            <td><input type="text" id="rangeUpper${index}" value="${channel.range_upper}" readonly></td>
            <td><input type="text" id="scale${index}" value="${channel.scale}" required></td>
            <td><input type="text" id="offset${index}" value="${channel.offset}" required></td>
            <td><input type="text" id="fs${index}" value="${channel.fs}" readonly></td>
            <td><input type="number" id="resampleFactor${index}" value="${channel.resample_factor}" readonly></td>
            <td>
                <select id="axisIndex${index}">
                    <option value="0" ${channel.axis === 0 ? 'selected' : ''}>0</option>
                    <option value="1" ${channel.axis === 1 ? 'selected' : ''}>1</option>
                    <option value="2" ${channel.axis === 2 ? 'selected' : ''}>2</option>
                    <option value="3" ${channel.axis === 3 ? 'selected' : ''}>3</option>
                </select>
            </td>

        `;

        channelsTbody.appendChild(row);

        document.getElementById(`name${index}`).addEventListener('input', handleInputChange);
        document.getElementById(`scale${index}`).addEventListener('input', handleInputChange);
        document.getElementById(`offset${index}`).addEventListener('input', handleInputChange);
        document.getElementById(`activated${index}`).addEventListener('change', handleInputChange);
        document.getElementById(`axisIndex${index}`).addEventListener('change', handleInputChange);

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
    $.ajax({
        type: 'POST',
        url: '/set_config_axes',
        data: { config: configLines },
        success: function(response) {
            console.log(response);

        },
        error: function(error) {
            console.error('Error:', error);
        }
    });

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
        const line = `[[channel]]\nindex = ${channel.index}\nname = "${name}"\nsignal_type = "${signalType}"\nrange_lower = ${rangeLower}\nrange_upper = ${rangeUpper}\nscale = ${scale}\noffset = ${offset}\nfs = ${channel.fs}\nresample_factor = ${resampleFactor}\nactive = ${activated}\naxis = ${axisNr}\n\n`;
        configLines += line;
    });



    
    // send generated toml string to server where it will be saved as configName.toml
    var configName = $('#configName').val();
    $.ajax({
        type: 'POST',
        url: '/set_config',
        data: { config: configLines, configName: configName },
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

// load configuration from server
function loadConfig(){$
    var selectedIndex = document.getElementById('selectConfigFile').selectedIndex;
    console.log("Selected Index", selectedIndex);
    if (selectedIndex >0){
        var selectedConfigFile = document.getElementById('selectConfigFile').value;
        console.log("Selected Config File", selectedConfigFile);

        $.ajax({
        type: 'POST',
        url: '/load_config',
        data: { configFileName: selectedConfigFile },
        success: function(response) {
            console.log(response);
            get_channel_info();
        },
        error: function(error) {
            console.error('Error:', error);
        }
      });
    }else{
        console.log("No Config File Selected");
        alert("No File selected!");
        return;
    }
}


// fetch available toml files (names) from server
function fetchAvailableTomlFiles() {
    fetch('/get_toml_files')
    .then(function(response) {
        return response.json();
    })
    .then(function(data) {
        // Update the options in the file input dropdown
        var fileInput = document.getElementById('selectConfigFile');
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

