/**
 * File: shared_functions.js
 * Description: contains general functions use by several pages
 * Author: Mirjam Abegglen abem@zhaw.ch
 * Created: 2024-10-29
 * Last Updated: 2024-11-01
 * Classes: 

 */
function setOrientationContent() {
  let orientation = window.screen.orientation
  if(orientation.angle % 180 == 90){
    document.getElementById('body-portrait').style.display = 'none'
    document.getElementById('body-landscape').style.display = 'block'
    window.screen.orientation.lock(orientation.type)
  } else if(orientation.angle % 180 == 0){
    document.getElementById('body-portrait').style.display = 'block'
    document.getElementById('body-landscape').style.display = 'none'
  }
}

window.addEventListener('orientationchange', () => {setOrientationContent()})
document.addEventListener("DOMContentLoaded", () => {setOrientationContent()})

function checkSwitches(switchStates) {
  var idText = "textCH";   // Base ID for text field elements
  var i = 0;               // Loop index, not currently used but defined for potential extension

  // Loop through each element in the switchContainerArray
  for (let i = 0; i < switchContainerArray.length; i++) {

      // Retrieve the index and input element of the current switch
      var ch_index = switchContainerArray[i].index;
      var inputElement = switchContainerArray[i].querySelector("input[type='checkbox']");

      // Check if the switch is on (checked) or off (unchecked)
      if (inputElement.checked) {
          switchStates[ch_index] = 1; // Mark the switch as on in the passed switchStates array
      } else {
          switchStates[ch_index] = 0; // Mark the switch as off
          
          // Clear the plot data for the channel when the switch is off
          plotData[ch_index].y = Array(channelDataArray[ch_index].nr_of_points).fill(null);
          
          // Clear the text content in the associated text field
          var textField = document.getElementById(idText + ch_index);
          if (textField) {
            textField.textContent = "";
          }else{
            console.log("Textfield does not exist.");
          }
      }
  }
}





// general functions
function updateLampColor(lamp, color){

  switch(color){
    case 1:
      if (lamp.classList.contains('lamp-red')){  // Stop old light if active
        lamp.classList.remove('lamp-red');
      }
      if (!lamp.classList.contains('lamp-green')){
        lamp.classList.add('lamp-green');
      }
      break;
    case 2:
      if (lamp.classList.contains('lamp-green')){  // Stop old light if active
        lamp.classList.remove('lamp-green');
      }
      if (!lamp.classList.contains('lamp-red')){
        lamp.classList.add('lamp-red');
      }
      break;
    default:
      if (lamp.classList.contains('lamp-green')){
        lamp.classList.remove('lamp-green');
      }
      if (lamp.classList.contains('lamp-red')){
        lamp.classList.remove('lamp-red');
      }
  }
}

function downsample(data, resampling_factor) {
  // Assuming data is an array of numbers
  const downsampledData = [];
  for (let i = 0; i < data.length; i += resampling_factor) {
      let sum = 0;
      for (let j = 0; j < resampling_factor; j++) {
          if (i + j < data.length) {
              sum += data[i + j];
          }
      }
      downsampledData.push(sum / resampling_factor); // Taking average
  }
  return downsampledData;
}

function calculateAverage(array){
  var total = 0;
  var count = 0;

  array.forEach(function(item,index){
      total+=item;
      count++;
  });

  return total/count;
}

function fetchAvailableFiles() {
  socket.emit('get_files', (response) => {
    if (response.error) {
        console.error('Error from server:', response.error);
        alert(response.error);
    } else {
      // Update the options in the file input dropdown
      var fileInput = document.getElementById('fileInput')
      fileInput.innerHTML = '<option value="">Select a file from the server</option>'
      response.available_files.forEach(function(file) {
          var option = document.createElement('option')
          option.value = file
          option.text = file
          fileInput.add(option)
      })
    }
  })
}

function loadFile(page_name) {
  var file_name = document.getElementById('fileInput').value;

  console.log("page name: ", page_name)
  socket.emit('load_file', { file_name: file_name, page_name: page_name }, (response) => {
    if (response.error) {
      console.error('Error from server:', response.error);
      alert(response.error);
    } else {
      data_loaded = true
    }
  })

  //   resetAll();
  //   resetPlot();
    // reset status lamp
    var lamp = document.getElementById("statusLamp");
    updateLampColor(lamp,0);

    document.getElementById("spinner-container").style.display = "flex";
}

class AxisData{
  constructor(index, name,  range_lower, range_upper, active){
      this.index = index
      this.name = name
      this.range_lower = range_lower
      this.range_upper = range_upper
      this.activated = active
  }
}

function createYAxisConfig(axisData) {
  console.log("Axis Data",axisData.index);
  // const isLeftSide = axisData.index <= 3;
  // const position = !isLeftSide ? (axisData.index === 2 ? 0.94 : 0.99) : (axisData.index === 1 ? 0.04 : 0.0);
 // Set position and overlaying properties uniquely for each axis
  let position;
  let overlaying;
  let anchor;
  let side;


  if (axisData.index === 0) {
    overlaying = undefined;         // Primary y-axis
    position = 0.0;                 // Position on the left by default
  } else if (axisData.index === 1) {
    overlaying = 'y';              // Overlay on the primary y-axis
    side = 'left';
    position = 0.04;           // Left side default positioning
    anchor='free'
  } else if (axisData.index === 2) {
    overlaying = 'y';              // Right side, overlay on primary
    side = 'right';
    position = 0.95;                // Position slightly off right edge
    anchor = 'x'
  } else if (axisData.index === 3) {
    // overlaying = 'y1';              // Overlay on primary y-axis
    position = 0.99;                // Further right
    anchor='free';
    overlaying = 'y';
    side='right';
  }

  
  return {
    title: axisData.name,
    range: [axisData.range_lower, axisData.range_upper],
    anchor: anchor,
    overlaying: overlaying,
    // overlaying: axisData.index === 0 ? undefined : 'y1',  // Only overlay if index > 1
    side: side,                  // Primary axis on the left
    position: position,     // Custom position for the third axis
    visible: axisData.activated                            // Control visibility based on `activated`
  };
}

async function get_plot_settings(){
  const axisDataArray = []
  return new Promise((resolve, reject) => {
    socket.emit('get_plot_settings', (response) => {
      console.log("Plot Settings",response)
      response.message.axis.forEach((axis)=> axisDataArray.push(new AxisData(axis.index,axis.name,axis.range_lower,axis.range_upper,axis.active)))
      console.log("Axis Data Array",axisDataArray)
      if (response.error) {
        reject([])
      } else {
        resolve(axisDataArray)
      }
    })
  })
}

function store_value(key, value) {
  window.sessionStorage.setItem(key, value)
}

function get_value(key) {
  var value = window.sessionStorage.getItem(key)
  return value
}

function socket_connect() {
  sid = get_value('sid')
  signature = get_value("signature")
  var socket = io.connect(
      'http://' + document.domain + ':' + location.port + '/',{
          query: {
            session_id: sid
          }
      }
  )

  socket.on('check_alive', function(callback) {
    callback(true)  // return true: "session is still active"
  })

  socket.on('save_sid', function(msg) {
      store_value('sid', msg.sid)
      sid = msg.sid
  })

  socket.on('set_controller', function() {
    document.getElementById('role-indicator').textContent = 'Controller'
    document.getElementById('btn-control-request').style.display = 'none'
    document.getElementById('btn-control-relinquish').style.display = 'inline-block'
    on_control_state_change(true)
  })

  socket.on('close_connection', () => {
    alert("Connection closed by Digital Wolfram.")
    window.location.replace('farewell')
  })

  socket.on('connection_refused', () => {
    alert("No free connections to Digital Wolfram")
    window.location.replace('timeout')
  })
  
  on_control_state_change(false)  // disable all elements that should not be available per default
  return socket
}

function request_control() {
  sid = get_value('sid')
  socket.emit('request_control', {sid: sid}, (response) => {
    if (response.error) {
        console.error('Error from server:', response.error);
        alert(response.error);
    } else {
        console.log(response)
    }
  })
}

function relinquish_control() {
  sid = get_value('sid')
  socket.emit('relinquish_control', {sid: sid}, (response) => {
    if (response.error) {
        console.error('Error from server:', response.error);
        alert(response.error);
    } else {
      document.getElementById('role-indicator').textContent = 'Observer'
      document.getElementById('role-indicator').style.display = 'none'
      document.getElementById('btn-control-request').style.display = 'none'
      document.getElementById('btn-control-relinquish').style.display = 'none'
      on_control_state_change(false)
    }
  })
}

function on_control_state_change(new_state) {
  const controller_elements = document.getElementsByClassName('controller-only')
  for (const element of controller_elements) {
    element.disabled = !new_state
  }
}