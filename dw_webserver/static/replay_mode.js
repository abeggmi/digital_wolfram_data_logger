 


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
var nr_of_points = 40000;
var socket = io.connect('http://' + document.domain + ':' + location.port + '/test');

var fifoBuffer1 = new FifoBuffer(40000);
var fifoBuffer2 = new FifoBuffer(40000);
var fifoBuffer3 = new FifoBuffer(1600);
var fifoBuffer4 = new FifoBuffer(1600);
var fifoBuffer5 = new FifoBuffer(1600);
var fifoBuffer6 = new FifoBuffer(1600);



socket.on('connect', function() {
    console.log('Connected to server');
});

var lastUpdateTimestamp = performance.now();

const samplingRate = 10000; // 10 kHz

// Calculate the number of samples
const duration = 4; // seconds
const numSamples = duration * samplingRate;

// Create the time vector
const timeVector = [];
for (let i = 0; i < numSamples; i++) {
const time = i / samplingRate; // time in seconds
timeVector.push(time);
}

const samplingRate2 =400; // 10 kHz

// Calculate the number of samples
const numSamples2 = duration * samplingRate2;

// Create the time vector
const timeVector2 = [];
for (let i = 0; i < numSamples2; i++) {
const time2 = i / samplingRate2; // time in seconds
timeVector2.push(time2);
}

var layout = {
    title: 'Replay Data',
    xaxis: { title: 'time [s]', range: [0, 4] },
    yaxis1: { title: 'V / A', range: [-100, 100] },
    yaxis2: { title: 'Analog', range: [-1, 1] ,overlaying:'y1',side:'right'},
    //responsive: false,
    //editable: false,
    //displayModeBar: false,
    //staticPlot: true,
    //showlegend:false
};

// Generate random line data
var randomLineData = [];
for (let i = 0; i < nr_of_points; i++) {
    randomLineData.push(Math.random());
}
var randomLineData2 = [];
for (let i = 0; i < 1600; i++) {
    randomLineData2.push(Math.random());
}
var data = [{
    x: timeVector, 
    y: fifoBuffer1.toArray(), 
    type: 'scattergl',
    name: 'Voltage',
    yaxis: 'y1'
},
{
    x: timeVector, 
    y: fifoBuffer2.toArray(), 
    type: 'scattergl',
    name: 'Current',
    yaxis: 'y1'
},
{
    x: timeVector2, 
    y: fifoBuffer3.toArray(), 
    type: 'scattergl',
    name: 'An1',
    yaxis: 'y2'
},
{
    x: timeVector2, 
    y: fifoBuffer4.toArray(), 
    type: 'scattergl',
    name: 'An2',
    yaxis: 'y2'
},
{
    x: timeVector2, 
    y: fifoBuffer5.toArray(), 
    type: 'scattergl',
    name: 'An3',
    yaxis: 'y2'
},
{
    x: timeVector2, 
    y: fifoBuffer6.toArray(), 
    type: 'scattergl',
    name: 'An4',
    yaxis: 'y2'
}

]; 

Plotly.newPlot("replay-chart", data, layout, {staticPlot:true});




socket.on('connect', function() {
    console.log('Connected to server');
});

var lastUpdateTimestamp = performance.now();

socket.on('update_data_replay', function(msg) {
    var plot = document.getElementById('replay-chart');
    console.log(plot)
    if (msg == null || msg.data.length != 1080) {
        // If the length is not as expected, do not update the chart
        console.warn('no valid message');
        return;
    }
    console.log("received data: ",msg.data.length, "bytes");
    // Calculate the time elapsed since the last update
    const currentTime = performance.now();
    const timeElapsed = currentTime - lastUpdateTimestamp;

    console.log('Time elapsed:', timeElapsed);
    lastUpdateTimestamp = currentTime;

    // Log the update rate (updates per second)
    //const updateRate = 1000 / timeElapsed; // Convert to updates per second
    //console.log('Update rate:', updateRate.toFixed(2), 'updates per second');

    const halfLength = msg.data.length / 2;

    const dataForDataset1 = msg.data.slice(0, 500);
    const dataForDataset2 = msg.data.slice(500,1000);
    const dataForDataset3 = msg.data.slice(1000,1020);
    const dataForDataset4 = msg.data.slice(1020,1040);
    const dataForDataset5 = msg.data.slice(1040,1060);
    const dataForDataset6 = msg.data.slice(1060,1080);


    // Update the fifoBuffer with the new data
    fifoBuffer1.push(dataForDataset1);
    fifoBuffer2.push(dataForDataset2);
    fifoBuffer3.push(dataForDataset3);
    fifoBuffer4.push(dataForDataset4);
    fifoBuffer5.push(dataForDataset5);
    fifoBuffer6.push(dataForDataset6);


    // Get the data arrays from the fifoBuffer
    const dataArray1 = fifoBuffer1.toArray();
    const dataArray2 = fifoBuffer2.toArray();
    const dataArray3 = fifoBuffer3.toArray();
    const dataArray4 = fifoBuffer4.toArray();
    const dataArray5 = fifoBuffer5.toArray();
    const dataArray6 = fifoBuffer6.toArray();


    // Update the Plotly plot with the new data

    
    
    data = [{
        x: timeVector, 
        y: dataArray1, 
        type: 'scattergl',
        name: 'Voltage',
        yaxis: 'y1'
    },
    {
        x: timeVector, 
        y: dataArray2, 
        type: 'scattergl',
        name: 'Current',
        yaxis: 'y1'

    },
    {
        x: timeVector2, 
        y: dataArray3, 
        type: 'scattergl',
        name: 'An1',
        yaxis: 'y2'
    },
    {
        x: timeVector2, 
        y: dataArray4, 
        type: 'scattergl',
        name: 'An2',
        yaxis: 'y2'
    },
    {
        x: timeVector2, 
        y: dataArray5, 
        type: 'scattergl',
        name: 'An3',
        yaxis: 'y2'
    },
    {
        x: timeVector2, 
        y: dataArray6, 
        type: 'scattergl',
        name: 'An4',
        yaxis: 'y2'
    }
    ]; 
    
    Plotly.react(plot,data,layout, {staticPlot:true});




});

function resetPlot(){
    // Update the fifoBuffer with the new data
    fifoBuffer1.reset();
    fifoBuffer2.reset();
    fifoBuffer3.reset();
    fifoBuffer4.reset();
    fifoBuffer5.reset();
    fifoBuffer6.reset();


    // Get the data arrays from the fifoBuffer
    const dataArray1 = fifoBuffer1.toArray();
    const dataArray2 = fifoBuffer2.toArray();
    const dataArray3 = fifoBuffer3.toArray();
    const dataArray4 = fifoBuffer4.toArray();
    const dataArray5 = fifoBuffer5.toArray();
    const dataArray6 = fifoBuffer6.toArray();


    // Update the Plotly plot with the new data


    
    data = [{
        x: timeVector, 
        y: dataArray1, 
        type: 'scattergl',
        name: 'Voltage',
        yaxis: 'y1'
    },
    {
        x: timeVector, 
        y: dataArray2, 
        type: 'scattergl',
        name: 'Current',
        yaxis: 'y1'
    },
    {
        x: timeVector2, 
        y: dataArray3, 
        type: 'scattergl',
        name: 'An1',
        yaxis: 'y2'
    },
    {
        x: timeVector2, 
        y: dataArray4, 
        type: 'scattergl',
        name: 'An2',
        yaxis: 'y2'
    },
    {
        x: timeVector2, 
        y: dataArray5, 
        type: 'scattergl',
        name: 'An3',
        yaxis: 'y2'
    },
    {
        x: timeVector2, 
        y: dataArray6, 
        type: 'scattergl',
        name: 'An4',
        yaxis: 'y2'
    }
    ]; 
    
    Plotly.react(plot,data,layout, {staticPlot:true});
}


socket.on('update_status', function(msg) {
    
    var lamp = document.getElementById("statusLamp");
    updateLampColor(lamp, msg.data);


});

socket.on('update_status_ASA', function(msg) {
    console.log("ASA Message", msg.data)
    var lamp = document.getElementById("statusLampASA");
    updateLampColor(lamp,msg.data);
});

socket.on('update_status_ASM', function(msg) {
    console.log("ASM Message", msg.data)
    if (msg.data == 1){
        var text = "HF";
    }else if (msg.data == 2){
        var text = "TOUCH";
    }else{
        var text = "NONE";
    }
    document.getElementById("textASM").value = text;
});

socket.on('update_status_AON', function(msg) {
    console.log("ARC Message", msg.data)
    var lamp = document.getElementById("statusLampAON");
    updateLampColor(lamp,msg.data);
});

socket.on('update_status_ASL', function(msg) {
    console.log("ASL Message", msg.data)
    var lamp = document.getElementById("statusLampASL");
    updateLampColor(lamp,msg.data);
});

socket.on('update_status_ASF', function(msg) {
    console.log("ASF Message", msg.data)
    var lamp = document.getElementById("statusLampASF");
    updateLampColor(lamp,msg.data);
});

socket.on('update_status_IMO', function(msg) {
    console.log("IMO Message", msg.data)
    if (msg.data==1){
        var text = "DC";
    }else if (msg.data==2){
        var text = "AC";
    }else{
        var text = "NONE";
    }
    document.getElementById("textIMO").value = text;
});

socket.on('update_status_POL', function(msg) {
    console.log("POL Message", msg.data)
    if (msg.data==1){
        var text = "DCEN";
    }else if (msg.data==2){
        var text = "DCEP";
    }else {
        var text = "NONE";
    }
    
    document.getElementById("textPOL").value = text;
});

socket.on('update_status_AUA', function(msg) {
    console.log("AUA Message", msg.data)
    if (msg.data==1){
        var text = "Low Arc Voltage";
    }else if (msg.data==2){
        var text = "High Arc Voltage";
    }else {
        var text = "NONE";
    }
    document.getElementById("textAUA").value = text;

});

socket.on('update_status_TUR', function(msg) {
    console.log("TUR Message", msg.data)
    var lamp = document.getElementById("statusLampTUR");
    updateLampColor(lamp,msg.data);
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

        fifoBuffer3.reset();
        fifoBuffer4.reset();
        fifoBuffer5.reset();
        fifoBuffer6.reset();
    
        chart2.data.datasets[0].data = fifoBuffer3.toArray();
        chart2.data.datasets[1].data = fifoBuffer3.toArray();
        chart2.data.datasets[2].data = fifoBuffer3.toArray();
        chart2.data.datasets[3].data = fifoBuffer3.toArray();
    
        chart2.update();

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



  function updateLampColor(lamp, color){
    console.log("Lamp Color", color)
    console.log("Lamp", lamp)
    if (color==1){
      if (!lamp.classList.contains('lamp-on')){
        lamp.classList.add('lamp-on');
      } 
    } else {
      if (lamp.classList.contains('lamp-on')){
        lamp.classList.remove('lamp-on');
      }
    }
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

