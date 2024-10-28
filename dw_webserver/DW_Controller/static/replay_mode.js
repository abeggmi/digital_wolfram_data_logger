
// global variables
var channelDataArray=[]
var shadedRegions;
var layout;
var plotData=[];
var nr_of_receive_values;
var nr_of_analog_channels = 29;
var switchStates = Array.from({length:nr_of_analog_channels}).fill(0);
var colormap = ['#5f4690', '#38a6a5', '#1d6996', '#e17c05', '#0f8554', '#73af48', '#edad08','#cc503e', '#94346e', '#6f4070', '#666666','#88ccee', '#cc6677', '#ddcc77', '#117733', '#332288', '#aa4499', '#44aa99', '#999933', '#882255', '#661100', '#888888','#e58606', '#5d69b1', '#52bca3', '#99c945', '#cc61b0', '#24796c', '#daa51b', '#2f8ac4', '#764e9f', '#ed645a', '#a5aa99']
var switchContainerArray = []
var infoContainerArray = []
var weld_mode = 0                   // 0: normal, 1: orbital
var plot_counter = 0;                                  
var plot_limit = 1;                 // with plot limit = 1, each update_data will also lead to a update of the plot, with plot limit =2 it will only be every second
var replay_speed = 0.25;


// Define the circle
let circleX = [];
let circleY = [];
let r = [];
for (let i = 0; i < 540; i++) {
    let rad = (180-i) * (Math.PI / 180);
    
    r.push(1+i/1000);
    circleX.push((1+i/1000)*Math.cos(rad));
    circleY.push((1+i/1000)*Math.sin(rad));
}

// Set the angle value in degrees
let angleInDegrees = 0;

// Convert the angle to radians
let angleInRadians = (180-angleInDegrees) * (Math.PI / 180);

// Calculate the x and y coordinates on the circle
let x_orbital = r[angleInDegrees]*Math.cos(angleInRadians);
let y_orbital = r[angleInDegrees]*Math.sin(angleInRadians);


// Data for the plot
let data_orbital = [
    {
        x: circleX,
        y: circleY,
        mode: 'line',
        name: 'Circle',
        line: {
            color: '#097479',
            width: 3
        },
        showlegend: false // Hide legend for this trace
    },
    {
        x: [x_orbital],
        y: [y_orbital],
        mode: 'markers',
        name: `Point at ${angleInDegrees}°`,
        marker: {
            size: 10,
            color: 'red'
        },
        showlegend: false // Hide legend for this trace
    }
];

// Layout for the plot
let layout_orbital = {
    title: `${angleInDegrees}°`,
    margin: {
        l: 40,
        r: 40,
        b: 40,
        t: 40,
        pad: 10
    },

    xaxis: {
        range: [-1.5, 1.5],
        zeroline: false,
        showticklabels: false
    },
    yaxis: {
        range: [-1.5, 1.5],
        scaleanchor: 'x',
        zeroline: false,
        showticklabels: false
    },
    height: 200,
    staticPlot: true // Disable interactivity
};

// Function to dynamically create and populate the container
function createPositionConainer() {
    const container = document.getElementById('positionContainer');
    
    // Left column with two sections
    const leftColumn = document.createElement('div');
    leftColumn.classList.add('left-column');

    const leftSection1 = createSection('Position','[mm]' ,'idPos', 0,'left-section');
    const leftSection2 = createSection('Speed', '[mm/min]','idVel', 0,'left-section');

    leftColumn.appendChild(leftSection1);
    leftColumn.appendChild(leftSection2);

    // Right column with one section
    const rightColumn = document.createElement('div');
    rightColumn.classList.add('right-column');
    rightColumn.appendChild(createSection('Movement','', 'idMov', 'no', 'right-section'));

    // Append columns to container
    container.appendChild(leftColumn);
    container.appendChild(rightColumn);
  }

  // Helper function to create a section with label and value
  function createSection(labelText, unitText, valueId, value,section_type) {
    const section = document.createElement('div');
    section.classList.add(section_type);

    const label = document.createElement('span');
    label.classList.add('label');
    label.textContent = labelText;

    const unit = document.createElement('span');
    unit.classList.add('unit');
    unit.textContent = unitText;

    label.appendChild(unit);


    const valueSpan = document.createElement('span');
    valueSpan.classList.add('value');
    valueSpan.id = valueId;
    valueSpan.textContent = value;

    section.appendChild(label);
    section.appendChild(valueSpan);

    return section;
  }



function createInfoContainer(id, idElement,labelText, nrOfCols) {
    // Create container div
    var containerDiv = document.createElement("div");
    containerDiv.classList.add(nrOfCols, "info-container"); // Add Bootstrap col-3 and info-container classes
    containerDiv.index = id;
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
    outputElement.id = idElement;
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
    containerDiv.name = labelText;
  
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

// Channel Data Class
class ChannelData{
    constructor(index,name, fs, nr_of_values_per_interval,nr_of_points, active){
        this.index = index
        this.name = name
        this.fs = fs;
        this.nr_of_values_per_interval = 0.05*fs;
        this.nr_of_points = nr_of_points
        this.fifoBuffer = new FifoBuffer(nr_of_points)
        this.timeVector = []
        this.active=active
        for (let i = 0; i < nr_of_points; i++) {
            const time = i /fs; // time in seconds
            this.timeVector.push(time);
        }
        if (this.fs<10){
            this.yaxis='y3'; //hardcoded --> oxygen sensor on third axis
        }else if (this.fs > 400){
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
var elapsed_times = new Array(10);
var k = 0;

// Definition of Websocket
var socket = io.connect('http://' + document.domain + ':' + location.port + '/test');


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
       
        xaxis: { title: 'time [s]', range: [0, 4] ,domain: [0, 0.94]},
        yaxis1: { title: 'V / A', range: [-100, 100] },
        yaxis2: { title: 'Analog', range: [-10, 10] ,overlaying:'y1',side:'right'},
        yaxis3: {title: 'Oxygen',range:[0,10000],overlaying:'y1',side:'right',position:0.99},
        height: 420,
        colorway : colormap,
    };


    console.log("channelDataArray: ", channelDataArray)

    // prepare data container
    channelDataArray.forEach((channel)=> plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis}))

    var counter = 0;
    for (let i = 0;i<nr_of_analog_channels;i++){


        if (channelDataArray[i].active==1){
            switchContainerArray.push(createSwitchContainer(i, colormap[i],channelDataArray[i].name));
            var idText = "textCH"+i;
            infoContainerArray.push(createInfoContainer(i,idText,channelDataArray[i].name, "col-3"))
            counter+=1;

            // Append the switch container  and infocontainer to corresponding to a parent element
            document.getElementById("plotSettings").appendChild(switchContainerArray[switchContainerArray.length-1]);
            document.getElementById("sensorMonitoring").appendChild(infoContainerArray[infoContainerArray.length-1])
        }
    }

    
    // for (let i = 0;i<switchContainerArray.length;i++){
    //     var name = switchContainerArray[i].name;

    //     if (name=='Voltage' || name=='Current' || name=='velocity' || name=='zAxis'){
    //         switchContainerArray[i].querySelector("input[type='checkbox']").checked=true;
    //     }
    //     if (weld_mode==1){
    //         if (name=='Motor I' || name=='Motor V' || name=='Tacho' || name=='Endswitch' || name=='Oxygen'){
    //             switchContainerArray[i].querySelector("input[type='checkbox']").checked=true;
    //         }
    //     }
    // }

    // Call the function to create container content
    createPositionConainer();
    
    

    // generate Plot
    Plotly.newPlot("replay-chart", plotData, layout, {staticPlot:true});


    // Render the plot
    if (weld_mode==1){
        Plotly.newPlot('orbitalChart', data_orbital, layout_orbital, {staticPlot:true});
    }

    // If weld mode ==0 show Position Container
    if (weld_mode==0){
        const container = document.getElementById('positionContainer');
        container.style.visibility = 'visible';
        console.log("make visible")

    }
   
}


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
    var switchId ="switch";
    var idText = "textCH";
    var i = 0;

    for (let i = 0;i<switchContainerArray.length;i++){

        var ch_index = switchContainerArray[i].index
        var inputElement = switchContainerArray[i].querySelector("input[type='checkbox']");

        if (inputElement.checked){
            switchStates[ch_index]=1;
        }else{
            switchStates[ch_index]=0;
            plotData[ch_index].y = Array(channelDataArray[ch_index].nr_of_points).fill(null);
            textField = document.getElementById(idText+ch_index);
            textField.textContent="";
        }

    }
  



}


function switchChanged() {
   

    checkSwitches();
}

socket.on('connect', function() {
    
});

socket.on('update_dashboard',function(msg){

    // Dashboard string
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
    channelDataArray.forEach((channel)=>
    {
        channel.fifoBuffer.reset()
        

    }
    );

    Plotly.react('replay-chart', plotData, layout, {static:false})
   
});

socket.on('update_localisation',function(msg){
    // console.log("localisation: ", msg.data)
    let angleInRadians = (180-msg.data) * (Math.PI / 180);
    x_orbital = r[Math.ceil(msg.data)]*Math.cos(angleInRadians);
    y_orbital = r[Math.ceil(msg.data)]*Math.sin(angleInRadians);

    data_orbital[1].x = [x_orbital];
    data_orbital[1].y = [y_orbital];

    layout_orbital.title = `${Math.ceil(msg.data)}°`;

    Plotly.react('orbitalChart', data_orbital, layout_orbital, {staticPlot:true});
});




socket.on('update_data_replay', function(msg) {

    if (measurement_running == 0){
        console.log("meaurement not running")
        return;
    }

    var plot = document.getElementById('replay-chart');

    if (msg == null || msg.data.length != nr_of_receive_values) {
        // If the length is not as expected, do not update the chart
        console.warn('no valid message');
        console.warn("message length: ", msg.data.length)
        return;
    }


    // Calculate the time elapsed since the last updatef
    const currentTime = performance.now();
    const timeElapsed = currentTime - lastUpdateTimestamp;

    if (weld_mode==0){
        document.getElementById("textArcLength").textContent = msg.data[nr_of_receive_values-4].toFixed(2);
        document.getElementById('idPos').textContent = msg.data[nr_of_receive_values-2].toFixed(1);
        document.getElementById('idVel').textContent = msg.data[nr_of_receive_values-1].toFixed(2);
        if (msg.data[nr_of_receive_values-3]==1){
            document.getElementById('idMov').textContent="yes";
        }else{
            document.getElementById('idMov').textContent="no";
        }
    }

    
    // console.log("movement status", msg.data[nr_of_receive_values-3], " position: ", msg.data[nr_of_receive_values-2], " speed: ", msg.data[nr_of_receive_values-1])
    // console.log("timeElapsed: ", timeElapsed);
    lastUpdateTimestamp = currentTime;

    // console.log("update data replay")

    
    if (k>=10){
        k=0;
        var average_time_elapsed = calculateAverage(elapsed_times);
        
       
        const avgTimePlotting = document.getElementById("avgTimePlotting");
        avgTimePlotting.value = average_time_elapsed.toFixed(2);
        console.log("elapsed times: ", elapsed_times)
        console.log("averate time elapsed: ", average_time_elapsed, " fps: ", (20*replay_speed)/plot_limit, "plot limnit: ", plot_limit)
        
    }
    
    
  
    // Update shaded Region
    for (var i = 0; i < shadedRegions.length; i++){

        if (i == shadedRegions.length-1){
            // check if turbulence is ongoing
            if (tur_ongoing == 1){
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
   
    

    const halfLength = msg.data.length / 2;
   

     // extract all data
     index_data = 0;
     channelDataArray.forEach((channel)=>{
 
        // console.log("channel: ", channel.index)
         if (switchStates[channel.index]==1 && channel.nr_of_values_per_interval){
             // extract correct data from msg and push it to fifoBuffer
             if (channel.fs>400 && resample_factor>1){
                 const dataForDataSet = downsample(msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval),resample_factor)
                 channel.fifoBuffer.push(dataForDataSet);
             }else{
                if (channel.index==28){
                    const dataForDataSet = msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval)
                    if (dataForDataSet>0){
                        channel.fifoBuffer.push(dataForDataSet);
                        plotData[channel.index].x = channel.timeVector;
                        plotData[channel.index].y = channel.fifoBuffer.toArray();
            
                        // write textfield
                        let lastValue = plotData[channel.index].y[channel.nr_of_points-1];
                        var id = "textCH"+channel.index;
                        textField = document.getElementById(id);
                        textField.textContent = lastValue.toFixed(1);
                    }
                    // console.log("channel: ", channel.index)
                }else{
                    const dataForDataSet = msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval)
                    channel.fifoBuffer.push(dataForDataSet);

                     // assign plotData
                    plotData[channel.index].x = channel.timeVector;
                    plotData[channel.index].y = channel.fifoBuffer.toArray();
        
                    // write textfield
                    let lastValue = plotData[channel.index].y[channel.nr_of_points-1];
                    var id = "textCH"+channel.index;
                    textField = document.getElementById(id);
                    textField.textContent = lastValue.toFixed(1);
                }
               
             }
 
            
 
         }
 
         // increment index for msg parsing
         index_data+=channel.nr_of_values_per_interval;
         
         
            
     });

     const timeCheckingBefore = performance.now();
     // Check if the plot container is in the viewport
     const rect = plot.getBoundingClientRect();
     const isInViewport = (
         rect.top >= 0 &&
         rect.left >= 0 &&
         rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
         rect.right <= (window.innerWidth || document.documentElement.clientWidth)
     );
 
     // Check if the browser tab is currently active
     const isTabActive = document.visibilityState === 'visible';
 
     // Check if the browser window is not minimized
     const isWindowNotMinimized = (window.outerWidth > 0 && window.outerHeight > 0);
 
     const timeCheckingAfter = performance.now();
     // console.log("time to check: ", timeCheckingAfter-timeCheckingBefore);
     
 
     if (plot_counter<plot_limit){
         plot_counter +=1;
     }else if (isTabActive && isWindowNotMinimized){
         plot_counter = 0;
         const timeCheckingBefore = performance.now();
         Plotly.react(plot,plotData,layout, {staticPlot:true});
         const timeCheckingAfter = performance.now();
         console.log("plotly react took: ", timeCheckingAfter-timeCheckingBefore);
         elapsed_times[k]=timeCheckingAfter-timeCheckingBefore;
         k+=1;
 
         plot_limit = Math.ceil((timeCheckingAfter-timeCheckingBefore)/(50/replay_speed)); // 50ms is the original intervall
         
         if (plot_limit ==0){
             plot_limit = 1;
         }else if (plot_limit>10){
             console.error("warning system overload");
             plot_limit = 10;
         }
         // plot_limit = 1;
         const fps = (20*replay_speed)/plot_limit;
         const outputFps = document.getElementById("fpsOutput");
         outputFps.value = fps.toFixed(2);
 
         // console.log('update plot, plot_limit', plot_limit);
     }else{
         plot_counter = 0;
     }

     return;


    // increment time measurement index
    // index+=1;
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

    // reset channel info
    channelDataArray=[]

    // set channel info
    msg.channels.forEach((channel)=> channelDataArray.push(new ChannelData(channel.channel_index,channel.name,channel.fs/channel.resample_factor,channel.fs/channel.resample_factor*0.05,channel.fs/channel.resample_factor*duration, channel.active)));

    // update plot Data
    plotData = []

    // prepare data container
    channelDataArray.forEach((channel)=> plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis}))
     
    // for oxygen channel CH28 set nr_of_receive values per interval to one (HARDCODED)
     channelDataArray[28].nr_of_values_per_interval=1;
    // react plot
    Plotly.react("replay-chart", plotData, layout, {staticPlot:true});

    // obtain nr of values that are reception for each interval
    nr_of_receive_values = 0;
    channelDataArray.forEach((channel)=> nr_of_receive_values+=channel.nr_of_values_per_interval);

    if (weld_mode==0){
        nr_of_receive_values+=4; // 3 values for movement data and 1 value for arc length
    }

    console.log("nr_of_reeive_values: ", nr_of_receive_values)
    // console.log(channelDataArray)
    // check switches
    checkSwitches();



});


socket.on('update_status', function(msg) {

    var lamp = document.getElementById("statusLamp");
    if (msg.data==1){
        updateLampColor(lamp,1);
    }else if (msg.data ==0){
        updateLampColor(lamp,2);
    }
    console.log("status", msg.data);
    // Hide spinner
    document.getElementById("spinner-container").style.display = "none";



});


socket.on('update_status_ASM', function(msg) {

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
    var lamp = document.getElementById("statusLampASL");
    updateLampColor(lamp,msg.data);
});

socket.on('update_status_IMO', function(msg) {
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

    if (msg.data==1){
        tur_ongoing = 1;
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

            },
            error: function(error) {
                console.error('Error:', error);
            }
        });
    
    });
});

function resetAll(){

    // if orbital mode is set reset angle
    if (weld_mode==1){
        let angleInRadians = (180) * (Math.PI / 180);
        data_orbital[1].x =r[0]*Math.cos(angleInRadians);;
        data_orbital[1].y = r[0]*Math.sin(angleInRadians);
        layout_orbital.title = `0°`;
        // console.log(data_orbital[1].x,data_orbital[1].y)
        Plotly.react('orbitalChart', data_orbital, layout_orbital, {staticPlot:true});
    }
     // set button label to "Start"
     var button = document.getElementById("btnStartPause");
     button.textContent = "Start";
     
     // clear dashboard
     dashboardOut.innerHTML = "";

     // clear output Texts Sensor Monitoring
     var id = "textCH";

    for (let i = 0;i<infoContainerArray.length;i++){
        ch_index = infoContainerArray[i].index;
        document.getElementById(id+ch_index).textContent = "";
    }

    document.getElementById('idPos').textContent = 0;
    document.getElementById('idVel').textContent = 0;
    document.getElementById('idMov').textContent="no";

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


    fetch('/get_channel_info_replay')
    .then(response => response.json())
    .then(data => {


        weld_mode = data.weld_mode


        data.channels.forEach((channel)=> channelDataArray.push(new ChannelData(channel.channel_index,channel.name,channel.fs/channel.resample_factor,channel.fs/channel.resample_factor*0.05,channel.fs/channel.resample_factor*duration, channel.active)));

        // for oxygen channel CH28 set nr_of_receive values per interval to one (HARDCODED)
        
        channelDataArray[28].nr_of_values_per_interval=1;
        // prepare plot according to channel data
        preparePlot();
        nr_of_receive_values = 0;
        channelDataArray.forEach((channel)=> nr_of_receive_values+=channel.nr_of_values_per_interval);
        if (weld_mode==0){
            nr_of_receive_values+=4; // 3 values for movement data and 1 value for arc length
        }
        // console.log("nr_of_receive_values: ", nr_of_receive_values)

        // set switch names
        // setSwitchNames();

        // check switches
        checkSwitches();



    })
    .catch(error => {
        console.error('Error fetching data:', error);
    });


    fetchAvailableFiles();
    // preparePlot();
    
     // prepare visualization Info
     const visInfoContainer = document.getElementById("visInfo");
     var fpsContainer = createInfoContainer(100,"fpsOutput","fps","col-12");
     visInfoContainer.appendChild(fpsContainer);
 
    
     var avgTimePlotting =  createInfoContainer(101,"avgTimePlotting","Time Elapsed","col-12");
     visInfoContainer.appendChild(avgTimePlotting);


};

window.onunload=function(){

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

    document.getElementById("spinner-container").style.display = "flex";
}

function speedSelect() {
    var selectedSpeed = document.getElementById('speedInput').value;
    replay_speed = selectedSpeed;
    console.log("replay speed: ", replay_speed);
    $.ajax({
    type: 'POST',
    url: '/speed_select',
    data: { textfield: selectedSpeed },
    success: function(response) {
    },
    error: function(error) {
        console.error('Error:', error);
    }
    });
}

