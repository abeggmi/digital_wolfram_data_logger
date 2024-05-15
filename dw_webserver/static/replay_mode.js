
// global variables
var channelDataArray=[]
var shadedRegion;
var layout;
var plotData=[];
var nr_of_receive_values;
var nr_of_analog_channels = 22;
var switchStates = Array.from({length:nr_of_analog_channels}).fill(0);
var colormap = ['#5f4690', '#38a6a5', '#1d6996', '#e17c05', '#0f8554', '#73af48', '#edad08','#cc503e', '#94346e', '#6f4070', '#666666','#88ccee', '#cc6677', '#ddcc77', '#117733', '#332288', '#aa4499', '#44aa99', '#999933', '#882255', '#661100', '#888888','#e58606', '#5d69b1', '#52bca3', '#99c945', '#cc61b0', '#24796c', '#daa51b', '#2f8ac4', '#764e9f', '#ed645a', '#a5aa99']
// Channel Data Class
class ChannelData{
    constructor(index,name, fs, nr_of_values_per_interval,nr_of_points){
        this.index = index
        this.name = name
        this.fs = fs;
        this.nr_of_values_per_interval = 0.05*fs;
        this.nr_of_points = nr_of_points
        this.fifoBuffer = new FifoBuffer(nr_of_points)
        this.timeVector = []
        for (let i = 0; i < nr_of_points; i++) {
            const time = i /fs; // time in seconds
            this.timeVector.push(time);
        }
        if (this.fs > 400){
            this.yaxis = 'y1'; // hard coded --> need to be adjusted
        }else{
            this.yaxis = 'y2';
        }

    }
 }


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
var resample_factor = 1;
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

// var fifoBuffer1 = new FifoBuffer(nr_of_points);
// var fifoBuffer2 = new FifoBuffer(nr_of_points);
// var fifoBuffer3 = new FifoBuffer(nr_of_points2);
// var fifoBuffer4 = new FifoBuffer(nr_of_points2);
// var fifoBuffer5 = new FifoBuffer(nr_of_points2);
// var fifoBuffer6 = new FifoBuffer(nr_of_points2);

// state of switches
// var voltageSwitchState = 1;
// var currentSwitchState = 1;
// var switch1State = 0;
// var switch2State = 0;
// var switch3State = 0;
// var switch4State = 0;

function preparePlot(){
    // Prepare Plot
    shadedRegions = []; // shaded regions for turbulence
    layout = {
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
        height: 420,
        colorway : colormap,
    };




    // prepare data container
    // channelDataArray.forEach((channel)=> plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis}))

    // generate Plot
    Plotly.newPlot("replay-chart", plotData, layout, {staticPlot:true});


}



// data container for chart
// var data = [{
//     x: timeVector, 
//     y: fifoBuffer1.toArray(), 
//     type: 'scattergl',
//     name: 'Voltage',
//     yaxis: 'y1'
// },
// {
//     x: timeVector, 
//     y: fifoBuffer2.toArray(), 
//     type: 'scattergl',
//     name: 'Current',
//     yaxis: 'y1'
// },
// {
//     x: timeVector2, 
//     y: fifoBuffer3.toArray(), 
//     type: 'scattergl',
//     name: 'An1',
//     yaxis: 'y2'
// },
// {
//     x: timeVector2, 
//     y: fifoBuffer4.toArray(), 
//     type: 'scattergl',
//     name: 'An2',
//     yaxis: 'y2'
// },
// {
//     x: timeVector2, 
//     y: fifoBuffer5.toArray(), 
//     type: 'scattergl',
//     name: 'An3',
//     yaxis: 'y2'
// },
// {
//     x: timeVector2, 
//     y: fifoBuffer6.toArray(), 
//     type: 'scattergl',
//     name: 'An4',
//     yaxis: 'y2'
// }

// ]; 

// Plotly.newPlot("replay-chart", data, layout, {staticPlot:true});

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

  function checkSwitches(){
    var idSwitch = "switch"
    var idText = "textCH"

    for (let i = 0;i<switchStates.length;i++){
        var id_tmp = idSwitch+i;
        var switch_tmp = document.getElementById(id_tmp);
        if (switch_tmp.checked){
            switchStates[i]=1;
        } else{
            switchStates[i]=0;
            if (data_loaded){
                plotData[i].y = Array(channelDataArray[i].nr_of_points).fill(null);
                channelDataArray[i].fifoBuffer.reset()
            }
            textField = document.getElementById(idText+i);
            textField.value="";

        }
    }

    //console.log("analog switches states: ", switchStates)
}


function switchChanged() {
   
    //console.log("Analog Switch Changed");
    checkSwitches();
}


// Switch event listeners
// function voltageSwitchChanged() {
    
//     //console.log("Voltage Switch Changed");
//     var voltageSwitch = document.getElementById('voltageSwitch');
    
//     if (voltageSwitch.checked){
//         voltageSwitchState = 1;
//     }else{
//         voltageSwitchState = 0;
//     }
    
// }

   
// function currentSwitchChanged() {
    
//     //console.log("Current Switch Changed");
//     var currentSwitch = document.getElementById('currentSwitch');
    
//     if (currentSwitch.checked){
//         currentSwitchState = 1;
//     }else{
//         currentSwitchState = 0;
//     }
    
// }

// function switch1Changed() {
   
//     //console.log("Analog 1 Switch Changed");
//     var switch1 = document.getElementById('switch1');

//     if (switch1.checked){
//         switch1State = 1;
//     }else{
//         switch1State = 0;
//     }
    
// }

// function switch2Changed() {

//     //console.log("Analog 2 Switch Changed");

//     var switch2 = document.getElementById('switch2');

//     if (switch2.checked){
//         switch2State = 1;
//     }else{
//         switch2State = 0;
//     }

// }

// function switch3Changed() {

//     //console.log("Analog 3 Switch Changed");

//     var switch3 = document.getElementById('switch3');

//     if (switch3.checked){
//         switch3State = 1;
//     }else{
//         switch3State = 0;
//     }

// }

// function switch4Changed() {

//     //console.log("Analog 4 Switch Changed");

//     var switch4 = document.getElementById('switch4');

//     if (switch4.checked){
//         switch4State = 1;
//     }else{
//         switch4State = 0;
//     }
// }
  
  

socket.on('connect', function() {
    //////console.log('Connected to server');
});

socket.on('update_dashboard',function(msg){

    // Dashboard string
    //console.log("Dashboard Message", msg.data);
    //console.log("Dashboard Message color", msg.color);

    const newLine = document.createElement('div');
    newLine.textContent = msg.data;
    newLine.style.backgroundColor = msg.color;
    newLine.style.fontSize = "16px";


    dashboardOut.appendChild(newLine);
    dashboardOut.scrollTop = dashboardOut.scrollHeight;
   
});

socket.on('replay_finished',function(msg){

    //console.log("replay finished")
    var button = document.getElementById("btnStartPause");
    button.textContent = "Start";
    measurement_running = 0;
    measurement_restart = 1;

    //reset plot data
    channelDataArray.forEach((channel)=>
    {
        channel.fifoBuffer.reset()
        

    }
    );

    Plotly.react('replay-chart', plotData, layout, {static:false})
   
});


socket.on('update_data_replay', function(msg) {


    
    if (measurement_running == 0){
        return;
    }

    var plot = document.getElementById('replay-chart');

    if (msg == null || msg.data.length != nr_of_receive_values) {
        // If the length is not as expected, do not update the chart
        console.warn('no valid message');
        return;
    }

    // Update shaded Region
    for (var i = 0; i < shadedRegions.length; i++){

        if (i == shadedRegions.length-1){
            // check if turbulence is ongoing
            if (tur_ongoing == 1){
                //console.log("time",index*0.05);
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

    //console.log('Time elapsed:', timeElapsed);
    lastUpdateTimestamp = currentTime;

    elapsed_times[k]=timeElapsed
    k+=1;
    if (k>=100){
        k=0;
        var average_time_elapsed = calculateAverage(elapsed_times);
        console.log("Time Elapsed per Update", average_time_elapsed);
   

    }

    const halfLength = msg.data.length / 2;


     // extract all data
     index_data = 0;
     channelDataArray.forEach((channel)=>{
 
         // //console.log("channel: ", channel.index);
         // //console.log("analog Switch State for channel: ",switchStates[channel.index]==1 )
         if (switchStates[channel.index]==1 && channel.nr_of_values_per_interval){
             // extract correct data from msg and push it to fifoBuffer
             if (channel.fs>400 && resample_factor>1){
                 const dataForDataSet = downsample(msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval),resample_factor)
                 channel.fifoBuffer.push(dataForDataSet);
             }else{
                 const dataForDataSet = msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval)
                //  //console.log("ch", channel.index)
                //  //console.log("length data ", dataForDataSet.length)
                 channel.fifoBuffer.push(dataForDataSet);
             }
 
             // assign plotData
             plotData[channel.index].x = channel.timeVector;
             plotData[channel.index].y = channel.fifoBuffer.toArray();
 
             // write textfield
             let lastValue = plotData[channel.index].y[channel.nr_of_points-1];
             var id = "textCH"+channel.index;
             textField = document.getElementById(id);
             textField.value = lastValue.toFixed(1);
 
         }
 
         // increment index for msg parsing
         index_data+=channel.nr_of_values_per_interval;
         
         
            
     });
 
 
     Plotly.react(plot,plotData,layout, {staticPlot:true});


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

    channelDataArray.forEach((channel)=>
    {
        channel.fifoBuffer.reset()
        plotData[channel.index].y=channel.fifoBuffer.toArray();

    }
    );

    // remove shaded Areas
    shadedRegions = [];
    layout.shapes = shadedRegions;

    Plotly.react('replay-chart',plotData,layout, {staticPlot:true});
}


socket.on('update_channel_info', function(msg) {
    //console.log("Channel Info", msg.channels)

    // reset channel info
    channelDataArray=[]

    // set channel info
    msg.channels.forEach((channel)=> channelDataArray.push(new ChannelData(channel.channel_index,channel.name,channel.fs/channel.resample_factor,channel.fs/channel.resample_factor*0.05,channel.fs/channel.resample_factor*duration)));

    // update plot Data
    plotData = []

    // prepare data container
    channelDataArray.forEach((channel)=> plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis}))

    // react plot
    Plotly.react("replay-chart", plotData, layout, {staticPlot:true});

    //console.log("plotData", plotData)

    // obtain nr of values that are reception for each interval
    nr_of_receive_values = 0;
    channelDataArray.forEach((channel)=> nr_of_receive_values+=channel.nr_of_values_per_interval);

    //console.log(channelDataArray)

    //console.log("nr of receive points", nr_of_receive_values)

    // check switches
    checkSwitches();

    //console.log("analog Switches: ", switchStates);


});


socket.on('update_status', function(msg) {
    //console.log("Status Message", msg.data)
    var lamp = document.getElementById("statusLamp");
    ////console.log("Status Lamp: ", lamp)
    updateLampColor(lamp, msg.data);


});


socket.on('update_status_ASM', function(msg) {
    //////console.log("ASM Message", msg.data)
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
    //console.log("ASL Message", msg.data)
    //////console.log("ASL Message", msg.data)
    var lamp = document.getElementById("statusLampASL");
    ////console.log("Status Lamp ASL: ", lamp)
    updateLampColor(lamp,msg.data);
});

socket.on('update_status_IMO', function(msg) {
    //////console.log("IMO Message", msg.data)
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
    //////console.log("POL Message", msg.data)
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
    //////console.log("TUR Message", msg.data)
    if (msg.data==1){
        tur_ongoing = 1;
        //console.log("TUR Startzed at",index*0.05)
        ////console.log("TUR Started")
        ////console.log("Shaded Regions", layout.shapes);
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
        //console.log("TUR Stopped at",index*0.05)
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

        //console.log("Star/Pause Replay");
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
            
            //console.log("Plotly.react")
            Plotly.react('replay-chart',plotData,layout, {staticPlot:false});
        }


        // Retrieve and display the label (text content) of the button
        var buttonLabel = button.textContent || button.innerText;



        
        // var textfieldValue = $('#measurementName').val();
        $.ajax({
            type: 'POST',
            url: '/btn_replay_start_click',
            //data: { textfield: textfieldValue },
            success: function(response) {
                //console.log(response);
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
     var id = "textCH";

    for (let i = 0;i<nr_of_analog_channels;i++){
        document.getElementById(id+i).value = "";
    }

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
    preparePlot();
    



};

window.onunload=function(){
  //console.log("Unload Replay Page");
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
        //console.log(response);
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

