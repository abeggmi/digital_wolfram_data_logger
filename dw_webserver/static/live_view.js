// global variables
var channelDataArray=[]
var shadedRegion;
var layout;
var plotData=[];
var nr_of_receive_values;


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
 
 // Definition of FIFO Buffer for Data Storage
class FifoBuffer {
    constructor(size) {
        this.size = size;
        var step = 20 / (size - 1); // Calculate the step size
        // this.buffer = []
        // for (var i = -10; i <= 10; i += step) {
        //     this.buffer.push(i);
        // }
    
        this.buffer = Array(size).fill(5);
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
var fs = 10000; // 10kHz rate that is sent by the server
var samplingRate1 = fs/resample_factor; // 10 kHz
var duration = 4; // seconds

// Calculate the number of samples for 10kHz signal
var numSamples = duration * samplingRate1;

// Create the time vector for 10kHz signal
var timeVector = [];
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

var running = 0;
var tur_ongoing = 0;
var nr_of_points = numSamples;
var nr_of_points2 = 1600; 
var lastUpdateTimestamp = performance.now();   
var index = 0;  
var dashboardOut = document.getElementById('dashboardOut');
var elapsed_times = new Array(100);
var k = 0;

var socket = io.connect('http://' + document.domain + ':' + location.port + '/test');


// var fifoBuffer1 = new FifoBuffer(nr_of_points);
// var fifoBuffer2 = new FifoBuffer(nr_of_points);
// var fifoBuffer3 = new FifoBuffer(nr_of_points2);
// var fifoBuffer4 = new FifoBuffer(nr_of_points2);
// var fifoBuffer5 = new FifoBuffer(nr_of_points2);
// var fifoBuffer6 = new FifoBuffer(nr_of_points2);

// state of switches
var voltageSwitchState = 1;
var currentSwitchState = 1;
var analogSwitch1State = 0;
var analogSwitch2State = 0;
var analogSwitch3State = 0;
var analogSwitch4State = 0;

function preparePlot(){

    // Prepare Plot Layout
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
        yaxis1: { title: 'V / A', range: [-10, 10] },
        yaxis2: { title: 'Analog', range: [-10, 10] ,overlaying:'y1',side:'right'},
        height: 380,
    };

    // prepare data container
    channelDataArray.forEach((channel)=> plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis}))


    // generate Plot
    Plotly.newPlot("live-chart", plotData, layout, {staticPlot:true});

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

function changeResampleFactor(){
    let dropdown = document.getElementById('precisionInput');

    if (running ==1){
        console.log("Measurement Running. Stops Measurement first. ")

        if (resample_factor ==1){
            dropdown.selectedIndex = 0;
        }else if (resample_factor==2){
            dropdown.selectedIndex = 1;
        }else if (resample_factor==0.5){
            dropdown.selectedIndex = 2;
        }
        return
    }else{
        var selectedResampleFactor = document.getElementById('precisionInput').value;
        resample_factor = 1/parseFloat(selectedResampleFactor);
        console.log("Selected Resample Factor: ", resample_factor);

        // adjust data container
        samplingRate1 = fs/resample_factor; // 10 kHz

        // Calculate the number of samples for 10kHz signal
        numSamples = duration * samplingRate1;

        // Create the time vector for 10kHz signal
        timeVector = [];
        for (let i = 0; i < numSamples; i++) {
            const time = i / samplingRate1; // time in seconds
            timeVector.push(time);
        }

        // create fifo buffers newly
        fifoBuffer1.size = numSamples;
        fifoBuffer2.size = numSamples;
        fifoBuffer1.reset()
        fifoBuffer2.reset()

        console.log("Length time Vecotr", timeVector.length)
        console.log("Length fifo Buffer1", fifoBuffer1.toArray().length)
        console.log("Length fifo Buffer2", fifoBuffer2.toArray().length)
        data[0].x = timeVector
        data[1].x = timeVector
        data[0].y = fifoBuffer1.toArray()
        data[1].y = fifoBuffer2.toArray()
    }
    
    
}

// Function to be called when the page loads
window.onload = function() {

    console.log("Live Page Loaded")
    $.ajax({
        type: 'POST',
        url: '/load_live_page',
        error: function (error) {
            console.error('Error:', error);
        }
    });

    fetch('/get_channel_info')
    .then(response => response.json())
    .then(data => {
        // Handle the received data here
        console.log(data.channels)

        data.channels.forEach((channel)=> channelDataArray.push(new ChannelData(channel.channel_index,channel.name,channel.fs/channel.resample_factor,channel.fs/channel.resample_factor*0.05,channel.fs/channel.resample_factor*duration)));

        console.log("channel data array", channelDataArray)
        // prepare plot according to channel data
        preparePlot();
        nr_of_receive_values = 0;
        channelDataArray.forEach((channel)=> nr_of_receive_values+=channel.nr_of_values_per_interval);

        console.log("nr of receive points", nr_of_receive_values)

    })
    .catch(error => {
        console.error('Error fetching data:', error);
    });
    
};



socket.on('connect', function() {
    console.log('Connected to server');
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

socket.on('update_data', function(msg) {

    if (running == 0){
        return;
    }
    var plot = document.getElementById('live-chart');
    
    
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

    const currentTime = performance.now();
    const timeElapsed = currentTime - lastUpdateTimestamp;

    elapsed_times[k]=timeElapsed
    k+=1;
    if (k>=100){
        k=0;
        var average_time_elapsed = calculateAverage(elapsed_times);
        console.log("Time Elapsed per Update", average_time_elapsed);
    }

    lastUpdateTimestamp = currentTime;

    
    // extract all data
    index_data = 0;
    channelDataArray.forEach((channel)=>{

        // extract correct data from msg and push it to fifoBuffer
        if (channel.fs>400 && resample_factor>1){
            const dataForDataSet = downsample(msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval),resample_factor)
            channel.fifoBuffer.push(dataForDataSet);
        }else{
            const dataForDataSet = msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval)
            channel.fifoBuffer.push(dataForDataSet);
        }

        index_data+=channel.nr_of_values_per_interval;

        // assign plotData
        plotData[channel.index].x = channel.timeVector;
        plotData[channel.index].y = channel.fifoBuffer.toArray();
        
           
    });


    Plotly.react(plot,plotData,layout, {staticPlot:true});

    // increment time measurement index
    index+=1;


    // if (resample_factor == 1){
    //     const dataForDataset1 = msg.data.slice(0, 500);
    //     const dataForDataset2 = msg.data.slice(500,1000);
    //     fifoBuffer1.push(dataForDataset1);
    //     fifoBuffer2.push(dataForDataset2);
    // }else if (resample_factor>1){
    //     const dataForDataset1 = downsample(msg.data.slice(0, 500), resample_factor);
    //     const dataForDataset2 = downsample(msg.data.slice(500,1000), resample_factor);
    //     fifoBuffer1.push(dataForDataset1);
    //     fifoBuffer2.push(dataForDataset2);

    // }

   
    // const dataForDataset3 = msg.data.slice(1000,1020);
    // const dataForDataset4 = msg.data.slice(1020,1040);
    // const dataForDataset5 = msg.data.slice(1040,1060);
    // const dataForDataset6 = msg.data.slice(1060,1080);


    // // Update the fifoBuffer with the new data
    // fifoBuffer3.push(dataForDataset3);
    // fifoBuffer4.push(dataForDataset4);
    // fifoBuffer5.push(dataForDataset5);
    // fifoBuffer6.push(dataForDataset6);


    // // Get the data arrays from the fifoBuffer
    // const dataArray1 = fifoBuffer1.toArray();
    // const dataArray2 = fifoBuffer2.toArray();
    // const dataArray3 = fifoBuffer3.toArray();
    // const dataArray4 = fifoBuffer4.toArray();
    // const dataArray5 = fifoBuffer5.toArray();
    // const dataArray6 = fifoBuffer6.toArray();


    // // Update the Plotly plot with the new data
    // if (voltageSwitchState ==1){
    //     data[0].y = dataArray1;
    //     document.getElementById("textArcVoltage").value = msg.data[499].toFixed(1);
    // }else{
    //     data[0].y = Array(dataArray1.length).fill(null);
    //     document.getElementById("textArcVoltage").value = '';
    // }
    // if (currentSwitchState ==1){
    //     data[1].y = dataArray2;
    //     document.getElementById("textArcCurrent").value = msg.data[999].toFixed(1);
        
    // }else{
    //     data[1].y = Array(dataArray2.length).fill(null);
    //     document.getElementById("textArcCurrent").value = '';
    // }
    // if (analogSwitch1State ==1){
    //     data[2].y = dataArray3;
    //     document.getElementById("textAnalog1").value = msg.data[1019].toFixed(1);
    // }else{
    //     data[2].y = Array(dataArray3.length).fill(null);
    //     document.getElementById("textAnalog1").value = '';
    // }
    // if (analogSwitch2State ==1){
    //     data[3].y = dataArray4;
    //     document.getElementById("textAnalog2").value = msg.data[1039].toFixed(1);
    // }else{
    //     data[3].y = Array(dataArray4.length).fill(null);
    //     document.getElementById("textAnalog2").value = '';
    // }
    // if (analogSwitch3State ==1){
    //     data[4].y = dataArray5;
    //     document.getElementById("textAnalog3").value = msg.data[1059].toFixed(1);
    // }else{
    //     data[4].y = Array(dataArray5.length).fill(null);
    //     document.getElementById("textAnalog3").value = '';
    // }
    // if (analogSwitch4State ==1){
    //     data[5].y = dataArray6;
    //     document.getElementById("textAnalog4").value = msg.data[1079].toFixed(1);
    // }else{
    //     data[5].y = Array(dataArray6.length).fill(null);
    //     document.getElementById("textAnalog4").value = '';
    // }
    


    // update text fields

    
    
    
    
    
    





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
        plotData[channel.index]=channel.fifoBuffer.toArray();

    }
    );

    // remove shaded Areas
    shadedRegions = [];
    layout.shapes = shadedRegions;

    Plotly.react('live-chart',plotData,layout, {staticPlot:true});
}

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


// JavaScript code to handle button click
$(document).ready(function () {
    $('#btnStart').on('click', function () {

        running = 1;
        
        var textfieldValue = $('#measurementName').val();
        $.ajax({
            type: 'POST',
            url: '/btn_start_click',
            data: { textfield: textfieldValue },
            success: function(response) {
                console.log(response);
            },
            error: function(error) {
                console.error('Error:', error);
            }
        });

        clearAll();
    
    });
});

    // JavaScript code to handle button click
$(document).ready(function () {
    $('#btnStop').on('click', function () {

        running = 0;

        // make plot resposive
        console.log("Plotly.react")
        Plotly.react('live-chart',plotData,layout, {staticPlot:false});
        // Send an AJAX request to the Flask route
        $.ajax({
            type: 'POST',
            url: '/btn_stop_click',
            //success: function (response) {
                //alert(response.message);
                // You can perform other actions here based on the server response
            //},
            error: function (error) {
                console.error('Error:', error);
            }
        });
    });
});

// JavaScript code to handle button click
$(document).ready(function () {
    $('#btnAutoTrig').on('click', function () {

        running = 0;
        var textfieldValue = $('#measurementName').val();
        // Send an AJAX request to the Flask route
        $.ajax({
            type: 'POST',
            url: '/btn_auto_trig_click',
            data: { textfield: textfieldValue },
            success: function(response) {
                console.log(response);
            },
            //success: function (response) {
                //alert(response.message);
                // You can perform other actions here based on the server response
            //},
            error: function (error) {
                console.error('Error:', error);
            }
        });

    resetPlot();
    });
});

    // JavaScript code to handle button click
    $(document).ready(function () {
    $('#btnClear').on('click', function () {

        // Send an AJAX request to the Flask route
        $.ajax({
            type: 'POST',
            url: '/btn_clear_click',
            error: function (error) {
                console.error('Error:', error);
            }
        });

        clearAll()


	
    });
});

function clearAll(){
    // clear dashboard
    dashboardOut.innerHTML = "";

    // clear output Texts Sensor Monitoring
    document.getElementById("textArcVoltage").value = "";
    document.getElementById("textArcCurrent").value = "";
    document.getElementById("textAnalog1").value = "";
    document.getElementById("textAnalog2").value = "";
    document.getElementById("textAnalog3").value = "";
    document.getElementById("textAnalog4").value = "";

    // clear status lamps
    var lampASL = document.getElementById("statusLampASL");
    var lampAUA = document.getElementById("statusLampAUA");
    var lampTUR = document.getElementById("statusLampTUR");
    updateLampColor(lampASL,0);
    updateLampColor(lampAUA,0);
    updateLampColor(lampTUR,0);

    // clear weld info
    document.getElementById("textASM").value = "";
    document.getElementById("textIMO").value = "";
    document.getElementById("textPOL").value = "";




    resetPlot();
    index = 0;
}
