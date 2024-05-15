// global variables
var channelDataArray=[]
var shadedRegion;
var layout;
var plotData=[];
var nr_of_receive_values;
var nr_of_analog_channels = 22;
var switchStates = Array.from({length:nr_of_analog_channels}).fill(0);
var colormap = ['#5f4690', '#38a6a5', '#1d6996', '#e17c05', '#0f8554', '#73af48', '#edad08','#cc503e', '#94346e', '#6f4070', '#666666','#88ccee', '#cc6677', '#ddcc77', '#117733', '#332288', '#aa4499', '#44aa99', '#999933', '#882255', '#661100', '#888888','#e58606', '#5d69b1', '#52bca3', '#99c945', '#cc61b0', '#24796c', '#daa51b', '#2f8ac4', '#764e9f', '#ed645a', '#a5aa99']
var switchContainerArray = []
var infoContainerArray = []

function createInfoContainer(id, labelText) {
    // Create container div
    var containerDiv = document.createElement("div");
    containerDiv.classList.add("col-3", "info-container"); // Add Bootstrap col-3 and info-container classes
  
    // Create center element
    var centerElement = document.createElement("center");
  
    // Create paragraph for label
    var labelParagraph = document.createElement("p");
    labelParagraph.textContent = labelText;
    labelParagraph.style.color = "#474747";
    labelParagraph.style.fontWeight = "bold";
    labelParagraph.style.marginBottom = "1px";
  
    // Create output element
    var outputElement = document.createElement("output");
    outputElement.id = "textCH" + id;
    outputElement.setAttribute("type", "text");
    outputElement.style.color = "grey";
    outputElement.style.fontWeight = "bold";
  
    // Append label and output to center element
    centerElement.appendChild(labelParagraph);
    centerElement.appendChild(outputElement);
  
    // Append center element to container div
    containerDiv.appendChild(centerElement);
  
    // Return the container div
    return containerDiv;
  }

function createSwitchContainer(id, color,labelText) {
    // Create container div
    var containerDiv = document.createElement("div");
    containerDiv.classList.add("col-6"); // Add Bootstrap col-5 class
    containerDiv.style.margin = "0px"; // Set margin to 0px
    containerDiv.style.padding = "0px"; // Set padding to 0px
    containerDiv.index = id;
  
    // Create switch container div
    var switchContainerDiv = document.createElement("div");
    switchContainerDiv.classList.add("switch-container");
    switchContainerDiv.id = "switchContainer" + id; // Set unique id
    
    // Create switch label paragraph
    var switchLabel = document.createElement("p");
    switchLabel.textContent = labelText;
    switchLabel.classList.add("switch-label");
    switchLabel.id = "switchLabel" + id; // Set unique id
    switchLabel.style.color = color; // Set label color
    
    // Create label for switch
    var label = document.createElement("label");
    label.classList.add("switch");
    
    // Create switch input
    var input = document.createElement("input");
    input.type = "checkbox";
    input.id = "switch" + id; // Set unique id
    input.onclick = switchChanged; // Set onclick event
    input.checked = true; // Checked by default
    
    // Create slider span
    var sliderSpan = document.createElement("span");
    sliderSpan.classList.add("slider", "round");
    sliderSpan.style.width = "30px"; // Set width of the slider
    sliderSpan.style.height = "17px"; // Set height of the slider
    
    // Append input and slider to label
    label.appendChild(input);
    label.appendChild(sliderSpan);
    
    // Append switch label and label to switch container
    switchContainerDiv.appendChild(switchLabel);
    switchContainerDiv.appendChild(label);
    
    // Append switch container to container div
    containerDiv.appendChild(switchContainerDiv);
  
    // Return the container div
    return containerDiv;
  }
  // Example usage:


  
 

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
// var voltageSwitchState = 1;
// var currentSwitchState = 1;
// var switch1State = 0;
// var switch2State = 0;
// var switch3State = 0;
// var switch4State = 0;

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
        yaxis1: { title: 'V / A', range: [-100, 100] },
        yaxis2: { title: 'Analog', range: [-10, 10] ,overlaying:'y1',side:'right'},
        height: 420,
        colorway: colormap,
    };

    // prepare data container
    channelDataArray.forEach((channel)=> plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis}))

    var counter = 0;
    for (let i = 0;i<nr_of_analog_channels;i++){

        if (channelDataArray[i].fs>0){
            switchContainerArray.push(createSwitchContainer(i, colormap[i],channelDataArray[i].name));
            infoContainerArray.push(createInfoContainer(i,channelDataArray[i].name))
            counter+=1;
            console.log(switchContainerArray)
            // Append the switch container  and infocontainer to corresponding to a parent element
            document.getElementById("plotSettings").appendChild(switchContainerArray[switchContainerArray.length-1]);
            document.getElementById("sensorMonitoring").appendChild(infoContainerArray[infoContainerArray.length-1])
        }
    }

    console.log("plotData",plotData)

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
// function voltageSwitchChanged() {
    
//     console.log("Voltage Switch Changed");
//     var voltageSwitch = document.getElementById('voltageSwitch');
    
//     if (voltageSwitch.checked){
//         voltageSwitchState = 1;
//     }else{
//         voltageSwitchState = 0;
//     }
    
// }

function checkSwitches(){
    var switchId ="switch";
    var idText = "textCH";
    var i = 0;

    for (let i = 0;i<switchContainerArray.length;i++){
        // console.log(switchContainerArray[i].index)
        var ch_index = switchContainerArray[i].index
        var inputElement = switchContainerArray[i].querySelector("input[type='checkbox']");
        // console.log(inputElement.checked);
        if (inputElement.checked){
            switchStates[ch_index]=1;
        }else{
            switchStates[ch_index]=0;
            plotData[ch_index].y = Array(channelDataArray[ch_index].nr_of_points).fill(null);
            textField = document.getElementById(idText+i);
            textField.value="";
        }
        // var switch_tmp = document.getElementById();
        // var ch_index = switchContainerArray[i].index;
        // console.log("ch_index", ch_index)
        // if (switch_tmp.checked){
        //     switchStates[i]=1;
        // }else{
        //     switchStates[i]=0;
        //     plotData[ch_index].y = Array(channelDataArray[ch_index].nr_of_points).fill(null);
        // }
    }
  
    // for (let i = 0;i<switchStates.length;i++){
    //     var id_tmp = idSwitch+i;
    //     var switch_tmp = document.getElementById(id_tmp);
    //     if (switch_tmp.checked){
    //         switchStates[i]=1;
    //     } else{
    //         switchStates[i]=0;
    //         plotData[i].y = Array(channelDataArray[i].nr_of_points).fill(null);
    //         channelDataArray[i].fifoBuffer.reset()
    //         textField = document.getElementById(idText+i);
    //         textField.value="";

    //     }
    // }

    console.log("analog switches states: ", switchStates)
}

// function setSwitchNames(){
//     console.log("set switch names")
//     var idSwitch = "switchLabel";

//     for (let i = 0;i<nr_of_analog_channels;i++){

//         textField = document.getElementById(idSwitch+i);
//         textField.innerText = channelDataArray[i].name;
//         console.log(textField.innterText)
//     }
// }


function switchChanged() {
   
    console.log("Analog Switch Changed");
    checkSwitches();
}


   
// function currentSwitchChanged() {
    
//     console.log("Current Switch Changed");
//     var currentSwitch = document.getElementById('currentSwitch');
    
//     if (currentSwitch.checked){
//         currentSwitchState = 1;
//     }else{
//         currentSwitchState = 0;
//     }
    
// }

// function switch1Changed() {
   
//     console.log("Analog 1 Switch Changed");
//     var switch1 = document.getElementById('switch1');

//     if (switch1.checked){
//         switch1State = 1;
//     }else{
//         switch1State = 0;
//     }
    
// }

// function switch2Changed() {

//     console.log("Analog 2 Switch Changed");

//     var switch2 = document.getElementById('switch2');

//     if (switch2.checked){
//         switch2State = 1;
//     }else{
//         switch2State = 0;
//     }


// }

// function switch3Changed() {

//     console.log("Analog 3 Switch Changed");

//     var switch3 = document.getElementById('switch3');

//     if (switch3.checked){
//         switch3State = 1;
//     }else{
//         switch3State = 0;
//     }

// }

// function switch4Changed() {

//     console.log("Analog 4 Switch Changed");

//     var switch4 = document.getElementById('switch4');

//     if (switch4.checked){
//         switch4State = 1;
//     }else{
//         switch4State = 0;
//     }
// }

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

        // set switch names
        // setSwitchNames();

        // check switches
        checkSwitches();

        console.log("analog Switches: ", switchStates);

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

    // Calculate the time elapsed since the last update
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

        // console.log("channel: ", channel.index);
        // console.log("analog Switch State for channel: ",switchStates[channel.index]==1 )
        if (switchStates[channel.index]==1 && channel.nr_of_values_per_interval){
            // extract correct data from msg and push it to fifoBuffer
            if (channel.fs>400 && resample_factor>1){
                const dataForDataSet = downsample(msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval),resample_factor)
                channel.fifoBuffer.push(dataForDataSet);
            }else{
                const dataForDataSet = msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval)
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

    var id = "textCH";

    for (let i = 0;i<nr_of_analog_channels;i++){
        document.getElementById(id+i).value = "";
    }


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
