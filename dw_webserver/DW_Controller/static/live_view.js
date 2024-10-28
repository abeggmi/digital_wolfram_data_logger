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
var weld_mode = 0 // 0: normal, 1: orbital
var plot_counter = 0;
var plot_limit = 1;
var fpsContainer;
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
    const leftSection2 = createSection('Speed', '[mm/s]','idVel', 0,'left-section');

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
  // Example usage:


  
 

class ChannelData{
    constructor(index,name, fs, nr_of_values_per_interval,nr_of_points, active){
        this.index = index
        this.name = name
        this.fs = fs;
        this.nr_of_values_per_interval = 0.05*fs;

        this.nr_of_points = nr_of_points
        this.fifoBuffer = new FifoBuffer(nr_of_points)
        this.timeVector = []
        this.active = active
        for (let i = 0; i < nr_of_points; i++) {
            const time = i /fs; // time in seconds
            this.timeVector.push(time);
        }
        if (this.fs<10){
            this.yaxis='y3'
        }else if (this.fs > 400){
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
var elapsed_times = new Array(10);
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
        xaxis: { title: 'time [s]', range: [0, 4] ,domain: [0, 0.94]},
        yaxis1: { title: 'V / A', range: [-100, 100] },
        yaxis2: { title: 'Analog', range: [-10, 10] ,overlaying:'y1',side:'right'},
        yaxis3: {title: 'Oxygen',range:[0,10000],overlaying:'y1',side:'right',position:0.99},
        height: 420,
        colorway: colormap,
    };

    // prepare data container
    channelDataArray.forEach((channel)=> plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis}))

    var counter = 0;
    for (let i = 0;i<nr_of_analog_channels;i++){

        if (channelDataArray[i].active==1){
            switchContainerArray.push(createSwitchContainer(i, colormap[i],channelDataArray[i].name));
            var idElement = "textCH"+i;
            infoContainerArray.push(createInfoContainer(i,idElement,channelDataArray[i].name, "col-3"))
            counter+=1;
            // Append the switch container  and infocontainer to corresponding to a parent element
            document.getElementById("plotSettings").appendChild(switchContainerArray[switchContainerArray.length-1]);
            document.getElementById("sensorMonitoring").appendChild(infoContainerArray[infoContainerArray.length-1])
        }
    }

    for (let i = 0;i<switchContainerArray.length;i++){
        // var name = switchContainerArray[i].name;

        // if (name=='Voltage' || name=='Current' || name=='velocity' || name=='zAxis'){
        //     switchContainerArray[i].querySelector("input[type='checkbox']").checked=true;
        // }
        // if (weld_mode==1){
        //     if (name=='Motor I' || name=='Motor V' || name=='Tacho' || name=='Endswitch' || name=='Oxygen'){
        //         switchContainerArray[i].querySelector("input[type='checkbox']").checked=true;
        //     }
        // }
    }


    // generate Plot
    Plotly.newPlot("live-chart", plotData, layout, {staticPlot:true});

    // Render the plot
    if (weld_mode==1){
        Plotly.newPlot('orbitalChart', data_orbital, layout_orbital, {staticPlot:true});
    }

     // Call the function to create container content
     createPositionConainer();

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


function changeResampleFactor(){
    let dropdown = document.getElementById('precisionInput');

    if (running ==1){
       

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
        // fifoBuffer1.size = numSamples;
        // fifoBuffer2.size = numSamples;
        // fifoBuffer1.reset()
        // fifoBuffer2.reset()


        // data[0].x = timeVector
        // data[1].x = timeVector
        // data[0].y = fifoBuffer1.toArray()
        // data[1].y = fifoBuffer2.toArray()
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

        weld_mode = data.weld_mode
        // Handle the received data here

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
        
        console.log("nr_of_receive_values: ", nr_of_receive_values)

        console.log(channelDataArray)
        console.log(switchContainerArray)
        // check switches
        checkSwitches();



    })
    .catch(error => {
        console.error('Error fetching data:', error);
    });

    // prepare visualization Info
    const visInfoContainer = document.getElementById("visInfo");
    fpsContainer = createInfoContainer(100,"fpsOutput","fps","col-12");
    visInfoContainer.appendChild(fpsContainer);

   
    var avgTimePlotting =  createInfoContainer(101,"avgTimePlotting","Time Elapsed","col-12");
    visInfoContainer.appendChild(avgTimePlotting);

    
    
};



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

socket.on('update_localisation_live',function(msg){
    // console.log("localisation: ", msg.data)
    let angleInRadians = (180-msg.data) * (Math.PI / 180);
    x_orbital = r[Math.ceil(msg.data)]*Math.cos(angleInRadians);
    y_orbital = r[Math.ceil(msg.data)]*Math.sin(angleInRadians);

    data_orbital[1].x = [x_orbital];
    data_orbital[1].y = [y_orbital];

    layout_orbital.title = `${Math.ceil(msg.data)}°`;

    Plotly.react('orbitalChart', data_orbital, layout_orbital, {staticPlot:true});
});

socket.on('update_data', function(msg) {

    
    if (running == 0){
        console.log("not running");
        return;
    }
    var plot = document.getElementById('live-chart');
    
    
    if (msg == null || msg.data.length != nr_of_receive_values) {
        // If the length is not as expected, do not update the chart
        console.warn('no valid message');
        return;
    }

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

    // Calculate the time elapsed since the last update
    const currentTime = performance.now();
    const timeElapsed = currentTime - lastUpdateTimestamp;


    if (k>=10){
        k=0;
        var average_time_elapsed = calculateAverage(elapsed_times);
        
       
        const avgTimePlotting = document.getElementById("avgTimePlotting");
        avgTimePlotting.value = average_time_elapsed.toFixed(2);
        console.log("elapsed times: ", elapsed_times)
        console.log("averate time elapsed: ", average_time_elapsed, " fps: ", 20/plot_limit, "plot limnit: ", plot_limit)
        
    }

    lastUpdateTimestamp = currentTime;

    
    // extract all data
    index_data = 0;
    channelDataArray.forEach((channel)=>{

        
        if (switchStates[channel.index]==1 && channel.nr_of_values_per_interval){
            // extract correct data from msg and push it to fifoBuffer
            if (channel.fs>400 && resample_factor>1){
                const dataForDataSet = downsample(msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval),resample_factor)
                channel.fifoBuffer.push(dataForDataSet);
            }else{
                if (channel.index==28){
                    const dataForDataSet = msg.data.slice(index_data,index_data+channel.nr_of_values_per_interval)
                    if (dataForDataSet>0){ // check if the value is legal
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

        plot_limit = Math.ceil((timeCheckingAfter-timeCheckingBefore)/50); // 50ms is the original intervall
        
        if (plot_limit ==0){
            plot_limit = 1;
        }else if (plot_limit>10){
            console.error("warning system overload");
            plot_limit = 10;
        }
        // plot_limit = 1;
        const fps = 20/plot_limit;
        const outputFps = document.getElementById("fpsOutput");
        outputFps.value = fps.toFixed(2);

        // console.log('update plot, plot_limit', plot_limit);
    }else{
        plot_counter = 0;
    }
   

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


// JavaScript code to handle button click
$(document).ready(function () {
    $('#btnStart').on('click', function () {

        running = 1;
        
        console.log("start measurement");
        var textfieldValue = $('#measurementName').val();
        $.ajax({
            type: 'POST',
            url: '/btn_start_click',
            data: { textfield: textfieldValue },
            success: function(response) {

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

    // if orbital mode is set reset angle
    if (weld_mode==1){
        let angleInRadians = (180) * (Math.PI / 180);
        data_orbital[1].x =r[0]*Math.cos(angleInRadians);;
        data_orbital[1].y = r[0]*Math.sin(angleInRadians);
        layout_orbital.title = `0°`;
        console.log(data_orbital[1].x,data_orbital[1].y)
        Plotly.react('orbitalChart', data_orbital, layout_orbital, {staticPlot:true});
    }

    // clear dashboard
    dashboardOut.innerHTML = "";

    // clear output Texts Sensor Monitoring

    var id = "textCH";

    for (let i = 0;i<infoContainerArray.length;i++){
        ch_index = infoContainerArray[i].index;
        // console.log("ch_index:", ch_index)
        document.getElementById(id+ch_index).textContent = "";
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
