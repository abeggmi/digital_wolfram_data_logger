 


class FifoBuffer {
    constructor(size) {
        this.size = size;
        this.buffer = Array(size).fill(null);
    }

    push(data) {
        if (Array.isArray(data)) {
            for (const dataPoint of data) {
                this.buffer.shift();
                this.buffer.push(dataPoint);
            }
        } else {
            this.buffer.shift()
            this.buffer.push(data);
        }
    }

    reset () {
        this.buffer = Array(this.size).fill(null);
    }

    toArray() {
        return Array.from(this.buffer);
    }
}
var running = 0;
var socket = io.connect('http://' + document.domain + ':' + location.port + '/test');

var fifoBuffer1 = new FifoBuffer(40000);
var fifoBuffer2 = new FifoBuffer(40000);

var ctx = document.getElementById('replay-chart').getContext('2d');
var chart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: Array(40000).fill(null).map((_, i) => i),
        datasets: [{
            label: 'Voltage',
            data: fifoBuffer1.toArray(),
            borderColor: 'rgba(255,0,0, 1)',
            borderWidth: 2,
            pointRadius: 0,
            spanGaps: true,
            showLines: false,
            fill: false
        },
        {
            label: 'Current',
            data: fifoBuffer2.toArray(),
            borderColor: 'rgba(0,0,255, 1)',
            borderWidth: 2,
            pointRadius: 0,
            spanGaps: true,
            showLines: false,
            fill: false,
            yAxisID: 'y2'
        }
        ]
    },
    options: {
        spanGaps: true,
        animation: false,
        showLines: false,

        scales: {
            x: {
                type: 'linear',
                position: 'bottom',

            },
            y:{
                type:'linear',
                min : -100,
                max : 100,
            },
            y2:{
                type:'linear',
                min : -10,
                max : 10,
            }
        }
        
    }
});

socket.on('connect', function() {
    console.log('Connected to server');
});

var lastUpdateTimestamp = performance.now();

socket.on('update_data_replay', function(msg) {
    //console.log('Received data:', msg.data);

    

    if (msg == null) {
        // If the length is not as expected, do not update the chart
        console.warn('no valid message');
        return;
    }

    // Calculate the time elapsed since the last update
    const currentTime = performance.now();
    const timeElapsed = currentTime - lastUpdateTimestamp;

    console.log('Time elapsed:', timeElapsed);
    lastUpdateTimestamp = currentTime;

    // Log the update rate (updates per second)
    //const updateRate = 1000 / timeElapsed; // Convert to updates per second
    //console.log('Update rate:', updateRate.toFixed(2), 'updates per second');

    const halfLength = msg.data.length / 2;

    const dataForDataset1 = msg.data.slice(0, halfLength);
    const dataForDataset2 = msg.data.slice(halfLength);

    // Update the FIFO buffer with the incoming data
    fifoBuffer1.push(dataForDataset1)//dataForDataset1);
    fifoBuffer2.push(dataForDataset2);

    // Update the chart with the data from the FIFO buffer
    chart.data.datasets[0].data = fifoBuffer1.toArray();
    chart.data.datasets[1].data = fifoBuffer2.toArray();

    

    chart.update();
});

socket.on('update_status', function(msg) {
    
    updateLampColor();


});

socket.on('update_status_ASA', function(msg) {
    console.log("ASA Message", msg.data)
    updateLampColorASA(msg.data);
});

socket.on('update_status_ARC', function(msg) {
    console.log("ARC Message", msg.data)
    updateLampColorARC(msg.data);
});

socket.on('update_status_ASM', function(msg) {
    console.log("ASM Message", msg.data)
    updateLampColorASM(msg.data);
});

// JavaScript code to handle button click start
$(document).ready(function () {
    $('#btnStartPause').on('click', function () {

        // Get the button element
        var button = document.getElementById("btnStartPause");

         // Toggle between "Start" and "Pause" labels
      if (button.textContent === "Start") {
        button.textContent = "Pause";
      } else if (button.textContent === "Pause") {
        button.textContent = "Start";
      }


        // Retrieve and display the label (text content) of the button
        var buttonLabel = button.textContent || button.innerText;
        console.log("Button label: " + buttonLabel);


        
        // var textfieldValue = $('#measurementName').val();
        $.ajax({
            type: 'POST',
            url: '/btn_replay_start_click',
            //data: { textfield: textfieldValue },
            success: function(response) {
                console.log(response);
            },
            error: function(error) {
                console.error('Error:', error);
            }
        });
    
    });
});

// Clear Button
$(document).ready(function () {
    $('#btnClear').on('click', function () {
        fifoBuffer1.reset();
        fifoBuffer2.reset();
        chart.data.datasets[0].data = fifoBuffer1.toArray();
	    chart.data.datasets[1].data = fifoBuffer2.toArray();

        chart.update();
        // Send an AJAX request to the Flask route
        $.ajax({
            type: 'POST',
            url: '/btn_replay_clear_click',
            error: function (error) {
                console.error('Error:', error);
            }
        });
    });
});

// Back Button
$(document).ready(function () {
    $('#btnBack').on('click', function () {
        // Send an AJAX request to the Flask route
        $.ajax({
            type: 'POST',
            url: '/btn_replay_back_click',
            error: function (error) {
                console.error('Error:', error);
            }
        });
    });
});


// Forward Button
$(document).ready(function () {
    $('#btnForward').on('click', function () {


        // Send an AJAX request to the Flask route
        $.ajax({
            type: 'POST',
            url: '/btn_replay_forward_click',
            error: function (error) {
                console.error('Error:', error);
            }
        });
    });
});

   // Function to update the lamp color based on conditions
   function updateLampColor() {
    // Your conditions here
    var conditionsMet = true; // Replace this with your actual conditions

    // Get the lamp element
    var lamp = document.getElementById("statusLamp");

    // Update the class to change the color
    lamp.classList.toggle("green", conditionsMet);
  }


  function updateLampColorASA(color) {


    // Get the lamp element
    var lamp = document.getElementById("statusLampASA");

    // Update the class to change the color
    if (color=="green"){
      if (!lamp.classList.contains('lamp-on')){
        lamp.classList.add('lamp-on');
      } 
    } else {
      if (lamp.classList.contains('lamp-on')){
        lamp.classList.remove('lamp-on');
      }
    }
  }

  function updateLampColorARC(color) {

    // Get the lamp element
    var lamp = document.getElementById("statusLampARC");

    // Update the class to change the color
    if (color=="green"){
      if (!lamp.classList.contains('lamp-on')){
        lamp.classList.add('lamp-on');
      } 
    } else {
      if (lamp.classList.contains('lamp-on')){
        lamp.classList.remove('lamp-on');
      }
    }
  }

  function updateLampColorASM(text) {
    console.log("Set ASM Text", text);
    document.getElementById("textASM").value = text;
  }

  function fetchAvailableFiles() {
    fetch('/get_files')
    .then(function(response) {
        return response.json();
    })
    .then(function(data) {
        // Update the options in the file input dropdown
        var fileInput = document.getElementById('fileInput');
        fileInput.innerHTML = '<option value="">Select a file from the server</option>';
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

// Function to be called when the page loads
window.onload = function() {
    fetchAvailableFiles();
    console.log("Hello from Fetch Files");
};

window.onunload=function(){
  console.log("Unload Replay Page");

  $.ajax({
    type: 'POST',
    url: '/btn_replay_stop_click',
    //data: { textfield: textfieldValue },
    success: function(response) {
        console.log(response);
    },
    error: function(error) {
        console.error('Error:', error);
    }
  });
}


function loadFile() {
  var selectedFile = document.getElementById('fileInput').value;

  console.log("Selected File", selectedFile);

  $.ajax({
    type: 'POST',
    url: '/load_file',
    data: { textfield: selectedFile },
    success: function(response) {
        console.log(response);
    },
    error: function(error) {
        console.error('Error:', error);
    }
});
}

function speedSelect() {
var selectedFile = document.getElementById('speedInput').value;

console.log("Selected File", selectedFile);

$.ajax({
  type: 'POST',
  url: '/speed_select',
  data: { textfield: selectedFile },
  success: function(response) {
      console.log(response);
  },
  error: function(error) {
      console.error('Error:', error);
  }
});
}

