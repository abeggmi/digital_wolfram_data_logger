// class definition for FifoBuffer
// Definition of FIFO Buffer for Data Storage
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

// Define Time Vectors for 10 kHz Signal
var resample_factor = 5;
const fs = 10000; // 10kHz rate that is sent by the server
const samplingRate1 = fs/resample_factor; // 10 kHz
const duration = 4; // seconds

// Calculate the number of samples for 10kHz signal
const numSamples = duration * samplingRate1;

// Create the time vector for 10kHz signal
const timeVector = [];
for (let i = 0; i < numSamples; i++) {
const time = i / samplingRate1; // time in seconds
timeVector.push(time);
}

// Derfine Time Vectors for 400 Hz Signal
const samplingRate2 =400; // 400 Hz

// Calculate the number of samples
const numSamples2 = duration * samplingRate2;

// Create the time vector
const timeVector2 = [];
for (let i = 0; i < numSamples2; i++) {
const time2 = i / samplingRate2; // time in seconds
timeVector2.push(time2);
}


// global variables

var tur_ongoing = 0;                                    // 0: no turbulence, 1: turbulence ongoing
var measurement_running = 0;
var measurement_restart = 0;
var nr_of_points = numSamples;                               // 4 seconds of data at 10 kHz
var nr_of_points2 = 1600;                               // 4 seconds of data at 400 Hz
var lastUpdateTimestamp = performance.now();            // to calculate the time elapsed since the last update
var index = 0;                                          // index for time calculation
var dashboardOut = document.getElementById('dashboardOut');
var data_loaded = false;
var elapsed_times = new Array(100);
var k = 0;

// Definition of Websocket
var socket = io.connect('http://' + document.domain + ':' + location.port + '/test');

var fifoBuffer1 = new FifoBuffer(nr_of_points);
var fifoBuffer2 = new FifoBuffer(nr_of_points);
var fifoBuffer3 = new FifoBuffer(nr_of_points2);
var fifoBuffer4 = new FifoBuffer(nr_of_points2);
var fifoBuffer5 = new FifoBuffer(nr_of_points2);
var fifoBuffer6 = new FifoBuffer(nr_of_points2);

// state of switches
var voltageSwitchState = 1;
var currentSwitchState = 1;
var analogSwitch1State = 0;
var analogSwitch2State = 0;
var analogSwitch3State = 0;
var analogSwitch4State = 0;




// Prepare Plot
var shadedRegions = []; // shaded regions for turbulence
var layout = {
    showlegend: false,
    shapes: shadedRegions,
    title:false,
    margin: {
        l: 40,
        r: 40,
        b: 40,
        t: 10,
        pad: 4
      },
    xaxis: { title: 'time [s]', range: [0, 4] },
    yaxis1: { title: 'V / A', range: [-100, 100] },
    yaxis2: { title: 'Analog', range: [-10, 10] ,overlaying:'y1',side:'right'},
    height: 380,
};

// data container for chart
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

// general functions
function updateLampColor(lamp, color){

    if (color==1){
      if (!lamp.classList.contains('lamp-green')){
        lamp.classList.add('lamp-green');
        
      } 
    }else if (color==2){
        if (!lamp.classList.contains('lamp-red')){
            lamp.classList.add('lamp-red');
        }
    } 
    else {
      if (lamp.classList.contains('lamp-green')){
        lamp.classList.remove('lamp-green');
      }
      if (lamp.classList.contains('lamp-red')){
        lamp.classList.remove('lamp-red');
      }
    }
  }


// Switch event listeners
function voltageSwitchChanged() {
    
    console.log("Voltage Switch Changed");
    var voltageSwitch = document.getElementById('voltageSwitch');
    
    if (voltageSwitch.checked){
        voltageSwitchState = 1;
    }else{
        voltageSwitchState = 0;
    }
    
}

   
function currentSwitchChanged() {
    
    console.log("Current Switch Changed");
    var currentSwitch = document.getElementById('currentSwitch');
    
    if (currentSwitch.checked){
        currentSwitchState = 1;
    }else{
        currentSwitchState = 0;
    }
    
}

function analogSwitch1Changed() {
   
    console.log("Analog 1 Switch Changed");
    var analogSwitch1 = document.getElementById('analogSwitch1');

    if (analogSwitch1.checked){
        analogSwitch1State = 1;
    }else{
        analogSwitch1State = 0;
    }
    
}

function analogSwitch2Changed() {

    console.log("Analog 2 Switch Changed");

    var analogSwitch2 = document.getElementById('analogSwitch2');

    if (analogSwitch2.checked){
        analogSwitch2State = 1;
    }else{
        analogSwitch2State = 0;
    }

}

function analogSwitch3Changed() {

    console.log("Analog 3 Switch Changed");

    var analogSwitch3 = document.getElementById('analogSwitch3');

    if (analogSwitch3.checked){
        analogSwitch3State = 1;
    }else{
        analogSwitch3State = 0;
    }

}

function analogSwitch4Changed() {

    console.log("Analog 4 Switch Changed");

    var analogSwitch4 = document.getElementById('analogSwitch4');

    if (analogSwitch4.checked){
        analogSwitch4State = 1;
    }else{
        analogSwitch4State = 0;
    }
}
  
  

socket.on('connect', function() {
    ////console.log('Connected to server');
});

socket.on('update_dashboard',function(msg){

    // Dashboard string
    console.log("Dashboard Message", msg.data);
    console.log("Dashboard Message color", msg.color);

    const newLine = document.createElement('div');
    newLine.textContent = msg.data;
    newLine.style.backgroundColor = msg.color;
    newLine.style.fontSize = "16px";


    dashboardOut.appendChild(newLine);
    dashboardOut.scrollTop = dashboardOut.scrollHeight;
   
});

socket.on('replay_finished',function(msg){

    var button = document.getElementById("btnStartPause");
    button.textContent = "Start";
    measurement_running = 0;
    measurement_restart = 1;

    //reset plot data
    fifoBuffer1.reset();
    fifoBuffer2.reset();
    fifoBuffer3.reset();
    fifoBuffer4.reset();
    fifoBuffer5.reset();
    fifoBuffer6.reset();

   
});


socket.on('update_data_replay', function(msg) {

    console.log("hello from update data replay")
    
    if (measurement_running == 0){
        return;
    }

    var plot = document.getElementById('replay-chart');

    if (msg == null || msg.data.length != 1080) {
        // If the length is not as expected, do not update the chart
        console.warn('no valid message');
        return;
    }

    // Update shaded Region
    for (var i = 0; i < shadedRegions.length; i++){

        if (i == shadedRegions.length-1){
            // check if turbulence is ongoing
            if (tur_ongoing == 1){
                console.log("time",index*0.05);
                shadedRegions[i].x0 = shadedRegions[i].x0-500/resample_factor*1/samplingRate1;
                shadedRegions[i].x1 = 4;
            }else{
                shadedRegions[i].x0 = shadedRegions[i].x0-500/resample_factor*1/samplingRate1;
                shadedRegions[i].x1 = shadedRegions[i].x1-500/resample_factor*1/samplingRate1;
            }
        }else{
            // move shaded region to the left
            shadedRegions[i].x0 = shadedRegions[i].x0 - 500/resample_factor/samplingRate1;
            shadedRegions[i].x1 = shadedRegions[i].x1 - 500/resample_factor/samplingRate1;
        }
    }

    

    // Calculate the time elapsed since the last update
    const currentTime = performance.now();
    const timeElapsed = currentTime - lastUpdateTimestamp;

    // console.log('Time elapsed:', timeElapsed);
    lastUpdateTimestamp = currentTime;

    elapsed_times[k]=timeElapsed
    k+=1;
    if (k>=100){
        k=0;
        var average_time_elapsed = calculateAverage(elapsed_times);
        console.log("Time Elapsed per Update", average_time_elapsed);
   

    }

    const halfLength = msg.data.length / 2;
    
    if (resample_factor == 1){
        const dataForDataset1 = msg.data.slice(0, 500);
        const dataForDataset2 = msg.data.slice(500,1000);
        fifoBuffer1.push(dataForDataset1);
        fifoBuffer2.push(dataForDataset2);
    }else if (resample_factor>1){
        const dataForDataset1 = downsample(msg.data.slice(0, 500), resample_factor);
        const dataForDataset2 = downsample(msg.data.slice(500,1000), resample_factor);
        fifoBuffer1.push(dataForDataset1);
        fifoBuffer2.push(dataForDataset2);

    }

    const dataForDataset3 = msg.data.slice(1000,1020);
    const dataForDataset4 = msg.data.slice(1020,1040);
    const dataForDataset5 = msg.data.slice(1040,1060);
    const dataForDataset6 = msg.data.slice(1060,1080);


    // Update the fifoBuffer with the new data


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
    if (voltageSwitchState ==1){
        data[0].y = dataArray1;
        document.getElementById("textArcVoltage").value = msg.data[499].toFixed(1);
    }else{
        data[0].y = Array(dataArray1.length).fill(null);
    }
    if (currentSwitchState ==1){
        data[1].y = dataArray2;
        document.getElementById("textArcCurrent").value = msg.data[999].toFixed(1);
    }else{
        data[1].y = Array(dataArray2.length).fill(null);
    }
    if (analogSwitch1State ==1){
        data[2].y = dataArray3;
        document.getElementById("textAnalog1").value = msg.data[1019].toFixed(1);
    }else{
        data[2].y = Array(dataArray3.length).fill(null);
    }
    if (analogSwitch2State ==1){
        data[3].y = dataArray4;
        document.getElementById("textAnalog2").value = msg.data[1039].toFixed(1);
    }else{
        data[3].y = Array(dataArray4.length).fill(null);
    }
    if (analogSwitch3State ==1){
        data[4].y = dataArray5;
        document.getElementById("textAnalog3").value = msg.data[1059].toFixed(1);
    }else{
        data[4].y = Array(dataArray5.length).fill(null);
    }
    if (analogSwitch4State ==1){
        data[5].y = dataArray6;
        document.getElementById("textAnalog4").value = msg.data[1079].toFixed(1);
    }else{
        data[5].y = Array(dataArray6.length).fill(null);
    }

    
    Plotly.react(plot,data,layout, {staticPlot:true});

    // update text fields

    
    
    
    
    
    


    // increment time measurement index
    index+=1;
});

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


function resetPlot(){
    // Update the fifoBuffer with the new data
    var plot = document.getElementById('replay-chart');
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
    data[0].y = dataArray1;
    data[1].y = dataArray2;
    data[2].y = dataArray3;
    data[3].y = dataArray4;
    data[4].y = dataArray5;
    data[5].y = dataArray6;
    

    // remove shaded Areas
    shadedRegions = [];
    layout.shapes = shadedRegions;
    
    Plotly.react(plot,data,layout, {staticPlot:true});
}


socket.on('update_status', function(msg) {
    console.log("Status Message", msg.data)
    var lamp = document.getElementById("statusLamp");
    //console.log("Status Lamp: ", lamp)
    updateLampColor(lamp, msg.data);


});


socket.on('update_status_ASM', function(msg) {
    ////console.log("ASM Message", msg.data)
    if (msg.data == 1){
        var text = "HF";
    }else if (msg.data == 2){
        var text = "TOUCH";
    }else{
        var text = "";
    }
    document.getElementById("textASM").value = text;
});

socket.on('update_status_ASL', function(msg) {
    console.log("ASL Message", msg.data)
    ////console.log("ASL Message", msg.data)
    var lamp = document.getElementById("statusLampASL");
    //console.log("Status Lamp ASL: ", lamp)
    updateLampColor(lamp,msg.data);
});

socket.on('update_status_IMO', function(msg) {
    ////console.log("IMO Message", msg.data)
    if (msg.data==1){
        var text = "DC";
    }else if (msg.data==2){
        var text = "AC";
    }else{
        var text = "";
    }
    document.getElementById("textIMO").value = text;
});

socket.on('update_status_POL', function(msg) {
    ////console.log("POL Message", msg.data)
    if (msg.data==1){
        var text = "DCEN";
    }else if (msg.data==2){
        var text = "DCEP";
    }else {
        var text = "";
    }
    
    document.getElementById("textPOL").value = text;
});

socket.on('update_status_AUA', function(msg) {

    var lamp = document.getElementById("statusLampAUA");
    if (msg.data==1 || msg.data==2){
        updateLampColor(lamp,2);
    }else {
        updateLampColor(lamp,0);
    }
});

socket.on('update_status_TUR', function(msg) {
    ////console.log("TUR Message", msg.data)
    if (msg.data==1){
        tur_ongoing = 1;
        console.log("TUR Startzed at",index*0.05)
        //console.log("TUR Started")
        //console.log("Shaded Regions", layout.shapes);
        var shadedRegion = {
            type: 'rect',
            xref: 'x',
            yref: 'paper',
            x0:4-500/resample_factor*1/samplingRate1,
            y0:0,
            x1:4,
            y1:100,
            fillcolor: 'red',
            opacity: 0.3,
            line:{
                width:0
            }
        };
        
        shadedRegions.push(JSON.parse(JSON.stringify(shadedRegion)));

    }else{
       
        tur_ongoing = 0;
        console.log("TUR Stopped at",index*0.05)
    }
    var lamp = document.getElementById("statusLampTUR");
    if (msg.data==1){
        updateLampColor(lamp,2);
    }else {
        updateLampColor(lamp,0);
    }
});

    

// JavaScript code to handle button click start
$(document).ready(function () {
    $('#btnStartPause').on('click', function () {

        // Get the button element
        var button = document.getElementById("btnStartPause");

        

         // Toggle between "Start" and "Pause" labels
        if (data_loaded == false){
            alert("No data loaded!");
            return
        }

        console.log("Star/Pause Replay");
        if (button.textContent === "Start") {
            button.textContent = "Pause";
            if (measurement_restart == 1){
                measurement_restart = 0;
                resetAll();
                resetPlot();
                index = 0;
            }
            measurement_running = 1;
        } else if (button.textContent === "Pause") {
            button.textContent = "Start";
            measurement_running = 0;

            // make plot interactive
            
            console.log("Plotly.react")
            Plotly.react('replay-chart',data,layout, {staticPlot:false});
        }


        // Retrieve and display the label (text content) of the button
        var buttonLabel = button.textContent || button.innerText;



        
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

function resetAll(){
     // set button label to "Start"
     var button = document.getElementById("btnStartPause");
     button.textContent = "Start";
     
     // clear dashboard
     dashboardOut.innerHTML = "";

     // clear output Texts Sensor Monitoring
     document.getElementById("textArcVoltage").value = "";
     document.getElementById("textArcCurrent").value = "";
     document.getElementById("textAnalog1").value = "";
     document.getElementById("textAnalog2").value = "";
     document.getElementById("textAnalog3").value = "";
     document.getElementById("textAnalog4").value = "";

     // clear status Lamps
     // var lamp = document.getElementById("statusLamp");
     // updateLampColor(lamp,0);
     lamp = document.getElementById("statusLampASL");
     updateLampColor(lamp,0);
     lamp = document.getElementById("statusLampAUA");
     updateLampColor(lamp,0);
     lamp = document.getElementById("statusLampTUR");
     updateLampColor(lamp,0);
}

// Clear Button
$(document).ready(function () {
    $('#btnClear').on('click', function () {

       
        resetAll();
        // clear file selection
        
        // var fileInput = document.getElementById('fileInput');
        // fileInput.value = '';
        
        // reset data loaded
        //data_loaded = false;

        // Send an AJAX request to the Flask route
        $.ajax({
            type: 'POST',
            url: '/btn_replay_clear_click',
            error: function (error) {
                console.error('Error:', error);
            }
        });

        resetPlot();
        index = 0;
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

    data_loaded = false;
    $.ajax({
        type: 'POST',
        url: '/load_replay_page',
        error: function (error) {
            console.error('Error:', error);
        }
    });

    fetchAvailableFiles();
};

window.onunload=function(){
  console.log("Unload Replay Page");
  data_loaded = false;

  $.ajax({
    type: 'POST',
    url: '/leave_replay_page',
    error: function (error) {
        console.error('Error:', error);
    }
});
}


function loadFile() {
  var selectedFile = document.getElementById('fileInput').value;


  $.ajax({
    type: 'POST',
    url: '/load_file',
    data: { textfield: selectedFile },
    success: function(response) {
        console.log(response);
        data_loaded = true;
    },
    error: function(error) {
        console.error('Error:', error);
        data_loaded = false;
    }
});

    resetAll();
    resetPlot();
    // reset status lamp
    var lamp = document.getElementById("statusLamp");
    updateLampColor(lamp,0);
}

function speedSelect() {
    var selectedFile = document.getElementById('speedInput').value;

    $.ajax({
    type: 'POST',
    url: '/speed_select',
    data: { textfield: selectedFile },
    success: function(response) {
    },
    error: function(error) {
        console.error('Error:', error);
    }
    });
}

