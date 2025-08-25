// global variables
var channelDataArray=[]
var axisDataArray = []   // contains plot axis settings
var shadedRegions=[];
var plotData=[];
var spectrumData = [{x: [], y: [], showlegend: false}];
var nr_of_receive_values;
var nr_of_analog_channels = 30; // TODO 29 analog channels, 1 channel corresponds to spectrometer 
var switchStates = Array.from({length:nr_of_analog_channels}).fill(0);
var colormap = ['#5f4690', '#38a6a5', '#1d6996', '#e17c05', '#0f8554', '#73af48', '#edad08','#cc503e', '#94346e', '#6f4070', '#666666','#88ccee', '#cc6677', '#ddcc77', '#117733', '#332288', '#aa4499', '#44aa99', '#999933', '#882255', '#661100', '#888888','#e58606', '#5d69b1', '#52bca3', '#99c945', '#cc61b0', '#24796c', '#daa51b', '#2f8ac4', '#764e9f', '#ed645a', '#a5aa99']
var switchContainerArray = []
var infoContainerArray = []
var weld_mode = 0                   // 0: normal, 1: orbital
var plot_counter = 0;                                  
var plot_limit = 1;                 // with plot limit = 1, each update_data will also lead to a update of the plot, with plot limit =2 it will only be every second
var replay_speed = 0.25;
var page_name = "replay";
let layout; // layout for the plot
let layout_spectrum;
let spectrometer_channel = 29  //TODO: Replace once defined better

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

data_spectrometer = {
    xs: [520, 352, 630, 700, 405, 293, 434, 777, 656, 820],
    labels: ['Cr', 'Ni', 'Mo', 'Ar', 'Fe', 'Mn', 'W', 'O', 'H', 'N']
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
var measurement_restart = 0;
var nr_of_points = numSamples;                          // 4 seconds of data at 10 kHz
var nr_of_points2 = 1600;                               // 4 seconds of data at 400 Hz
var lastUpdateTimestamp = performance.now();            // to calculate the time elapsed since the last update
var index = 0;                                          // index for time calculation
var dashboardOut = document.getElementById('dashboardOut');
var data_loaded = false;
var elapsed_times = new Array(10);
var k = 0;

// Definition of Websocket
socket = socket_connect()


function preparePlot(){
    // Prepare Plot
    shadedRegions = []; // shaded regions for turbulence

    console.log("channelDataArray: ", channelDataArray)

    // prepare data container
    channelDataArray.forEach((channel)=>{
        if (channel.index == spectrometer_channel){
            spectrumData = [{
                x:channel.wavelengths,
                y:channel.spectra,
                showlegend: false
            }]
            console.log("Spectrum Data: ", spectrumData)
            plotData.push({})
        } else {
            plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis})
        }
    })
    var counter = 0;
    for (let i = 0;i<nr_of_analog_channels-1;i++){ // TODO: i<nr_of_analog_channels-1 because last channel si spectrometer

        if (channelDataArray[i].active==1){
            switchContainerArray.push(createSwitchContainer(i, colormap[i],channelDataArray[i].name));
            var idText = "textCH"+i;
            infoContainerArray.push(createInfoContainer(i,idText,channelDataArray[i].name, "col-12"))
            counter+=1;

            // Append the switch container  and infocontainer to corresponding to a parent element
            document.getElementById("plotSettings").appendChild(switchContainerArray[switchContainerArray.length-1]);
            document.getElementById("sensorMonitoring").appendChild(infoContainerArray[infoContainerArray.length-1])
        }
    }

    console.log("axis Data Array: ", axisDataArray)
    // create layout for plot
    layout = {
        shapes: shadedRegions,
        title:false,
        margin: {
            l: 40,
            r: 40,
            b: 40,
            t: 10,
            pad: 4
        },
        xaxis: { title: 'time [s]', range: [0, 4] ,domain: [0.05, 0.95]},
        yaxis: createYAxisConfig(axisDataArray[0]),
        yaxis2: createYAxisConfig(axisDataArray[1]),
        yaxis3: createYAxisConfig(axisDataArray[2]),
        yaxis4: createYAxisConfig(axisDataArray[3]),
        height: 420,
        colorway: colormap,
    };


    console.log("layout: ", layout)
    
    // generate Plot
    Plotly.newPlot("plot-chart", plotData, layout, {staticPlot:true});


    // Render the plot
    if (weld_mode==1){
        Plotly.newPlot('orbitalChart', data_orbital, layout_orbital, {staticPlot:true});
    }
    
    // Call the function to create container content
    createPositionContainer();

    // If weld mode ==0 show Position Container
    if (weld_mode==0){
        const container = document.getElementById('positionContainer');
        container.style.display = 'flex';
        console.log("show position")
    } else {
        const container = document.getElementById('positionContainer');
        container.style.display = 'none';
        console.log("hide position")
    }

    highlight_shapes = []
    for(let i =0; i< data_spectrometer.xs.length; i++){
        highlight_shapes.push(
            {
                type: 'rect',
                xref: 'x',
                yref: 'paper',
                x0: data_spectrometer.xs[i] - 10,
                y0: 0,
                x1: data_spectrometer.xs[i] + 10,
                y1: 1,
                fillcolor: '#097479',
                opacity: 0.2,
                line: {
                    width: 0
                }
            }
        )
    }

    // create layout for spectrum
    layout_spectrum = {
        title: {text: "Spectrometry"},
        margin: {
            l: 40,
            r: 40,
            b: 40,
            t: 40,
            pad: 4
        },
        uirevision: 'true',
        xaxis: { title: 'Wavelength [nm]', autorange: true },
        yaxis: { title: 'Intensity [a.u.]', autorange: true },
        height: 400,
        colorway: colormap,
        shapes: highlight_shapes,
    };

    // generate Plot
    Plotly.newPlot("plot-spectrum-chart", spectrumData, layout_spectrum, {staticPlot:true});


}

function switchChanged() {

    checkSwitches(switchStates);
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

socket.on('update_device_replay', function(msg) {
    var spectrum = document.getElementById('plot-spectrum-chart');
    const dataForDataSet = msg.data
    spectrumData[0].y = dataForDataSet
    
    ys = Array(data_spectrometer.length)
    for(let i=0; i<data_spectrometer.xs.length; i++){
        center = spectrumData[0].x.findIndex((element) => element > data_spectrometer.xs[i])
        y_slice = dataForDataSet.slice(center - 50, center + 50)
        y_max = Math.max(...y_slice)
        ys[i] = y_max
    }
    y_offset = 0.1 * Math.max(...ys)
    for(let i=0; i<ys.length; i++){
        ys[i] = ys[i] + y_offset
    }
    spectrumData[1].y = ys

    if (spectrumData[0].y.length > 0 ){
        Plotly.react(spectrum, spectrumData, layout_spectrum, {staticPlot:true});
    }
})

socket.on('replay_finished',function(msg){


    var button = document.getElementById("btnStartPauseReplay");
    button.textContent = "Start";
    measurement_restart = 1;

    //reset plot data
    channelDataArray.forEach((channel)=>
    {
        if (channel.index == spectrometer_channel){
            channel.reset()
            spectrumData = [{
                x: channel.wavelengths,
                y: [],
                showlegend: false
            }]
        } else {
            channel.fifoBuffer.reset()
        }

    }
    );

    Plotly.react('plot-chart', plotData, layout, {static:false})
   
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

    var plot = document.getElementById('plot-chart');
    var spectrum = document.getElementById('plot-spectrum-chart');

    if (msg == null || msg.data.length != nr_of_receive_values) {
        // If the length is not as expected, do not update the chart
        console.warn('no valid message');
        console.warn("message length: ", msg.data.length, " expected: ", nr_of_receive_values)
        return;
    }


    // Calculate the time elapsed since the last updatef
    const currentTime = performance.now();
    const timeElapsed = currentTime - lastUpdateTimestamp;

    if (weld_mode==0){
        var position_status =  msg.data[nr_of_receive_values-14]
        var velocity_status = msg.data[nr_of_receive_values-13]
        
        document.getElementById("textLowPulseVoltage").textContent = msg.data[nr_of_receive_values-11].toFixed(2);
        document.getElementById("textHighPulseVoltage").textContent = msg.data[nr_of_receive_values-12].toFixed(2);
        document.getElementById("textLowPulseCurrent").textContent = msg.data[nr_of_receive_values-9].toFixed(2);
        document.getElementById("textHighPulseCurrent").textContent = msg.data[nr_of_receive_values-10].toFixed(2);
        document.getElementById("textLowPulseTime").textContent = msg.data[nr_of_receive_values-7].toFixed(2);
        document.getElementById("textHighPulseTime").textContent = msg.data[nr_of_receive_values-8].toFixed(2);
        document.getElementById("textAVCTouch").textContent = msg.data[nr_of_receive_values-6].toFixed(2);
        document.getElementById("textHeatInput").textContent = msg.data[nr_of_receive_values-5].toFixed(2);
        document.getElementById("textArcLength").textContent = msg.data[nr_of_receive_values-4].toFixed(2);
        if (position_status==1){
            document.getElementById('idPos').textContent = "acquiring"
        }else{
            document.getElementById('idPos').textContent = msg.data[nr_of_receive_values-2].toFixed(2);
        }
        
        if (velocity_status==1){
            document.getElementById('idVel').textContent = "acquiring";
        }else{
            document.getElementById('idVel').textContent = msg.data[nr_of_receive_values-1].toFixed(2);
        }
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
        if (switchStates[channel.index]==1 && channel.nr_of_values_per_interval && channel.index!=spectrometer_channel){ // TODO 29 corresponds to spectrometer which should not be plottet in this plot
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
                        textField.textContent = lastValue.toFixed(2);
                    }
                    // console.log("channel: ", channel.index)
                }else if (channel.index == spectrometer_channel){
                    console.log("Spectrum amplitudes: ", channel.spectra.lastValue())
                    spectrumData[0].x = channel.wavelenghts
                    spectrumData[0].y = channel.spectra.lastValue()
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
                    textField.textContent = lastValue.toFixed(2);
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
         Plotly.react(spectrum, spectrumData, layout_spectrum, {staticPlot:true});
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




function resetPlot(){
    // Update the fifoBuffer with the new data

    channelDataArray.forEach((channel)=>
    {
        if (channel.index == spectrometer_channel){
            channel.reset()
            ys = Array(data_spectrometer.length).fill(0.0)
            spectrumData = [{
                x: channel.wavelengths,
                y: [],
                showlegend: false
            },{
                mode: 'text',
                x: data_spectrometer.xs,
                y: ys,
                text: data_spectrometer.labels,
                showlegend: false
            }]
        } else {
            channel.fifoBuffer.reset()
            plotData[channel.index].y=channel.fifoBuffer.toArray();
        }

    }
    );

    // remove shaded Areas
    shadedRegions = [];
    layout.shapes = shadedRegions;

    Plotly.react('plot-chart',plotData,layout, {staticPlot:true});
    Plotly.react('plot-spectrum-chart',spectrumData,layout_spectrum, {staticPlot:true});
}


socket.on('update_channel_info', function(msg) {
    console.log("Update channel info", msg)

    // reset channel info
    channelDataArray=[]

    // set channel info
    msg.channels.forEach(
        (channel)=>{
            if (channel.channel_index == spectrometer_channel) {
                channelDataArray.push(
                    new SpectrometerData(
                        channel.channel_index,
                        channel.name,
                    )
                )

            } else {
                channelDataArray.push(
                    new ChannelData(
                        channel.channel_index,
                        channel.name,
                        channel.signal_type,
                        channel.range_lower,
                        channel.range_upper,
                        channel.scale,
                        channel.offset,
                        channel.fs,
                        channel.resample_factor,
                        channel.active,
                        channel.axis
                    )
                )
            }
        });

    // update plot Data
    plotData = []

    // prepare data container
    channelDataArray.forEach((channel)=> {
        plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis})
    })
     
    // for oxygen channel CH28 set nr_of_receive values per interval to one (HARDCODED)
     channelDataArray[28].nr_of_values_per_interval=1;
    // react plot
    Plotly.react("plot-chart", plotData, layout, {staticPlot:true});

    Plotly.react("plot-spectrum-chart", spectrumData, layout_spectrum, {staticPlot:true})

    // obtain nr of values that are reception for each interval
    nr_of_receive_values = 0;
    channelDataArray.forEach((channel)=> nr_of_receive_values+=channel.nr_of_values_per_interval);

    if (weld_mode==0){
        nr_of_receive_values+=14; // 3 values for movement data and 1 value for arc length, 1 value for heat input, 1 value for avc touch and 6 vbalues for pulsed, position_status and velocity status
    }

    console.log("nr_of_receive_values: ", nr_of_receive_values)
    // console.log(channelDataArray)
    // check switches
    checkSwitches(switchStates);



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

socket.on('update_status_SPC', function(msg) {

    var lamp = document.getElementById("statusLampSPC");
    console.log("SPC lamp update: ", msg.data)
    if ([0, 1].includes(msg.data)){
        console.log("SPC lamp set to: ", msg.data)
        updateLampColor(lamp,msg.data);
    }else{
        console.log("SPC lamp set to: ", 2)
        updateLampColor(lamp,2);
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
    $('#btnStartPauseReplay').on('click', function () {

        // Get the button element
        var button = document.getElementById("btnStartPauseReplay");

        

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
        } else if (button.textContent === "Pause") {
            button.textContent = "Start";

            // make plot interactive
            

            Plotly.react('plot-chart',plotData,layout, {staticPlot:false});
        }


        // Retrieve and display the label (text content) of the button
        var buttonLabel = button.textContent || button.innerText;

        // var textfieldValue = $('#measurementName').val();
        socket.emit('btn_replay_start_click', (response) => {
            if (response.error) {
                console.error('Error from server:', response.error);
                alert(response.error);
            } else {
                console.log(response)
            }
        })
    
    });

    $('#btnClearReplay').on('click', function () {

       
        resetAll();
        // clear file selection
        
        // var fileInput = document.getElementById('fileInput');
        // fileInput.value = '';
        
        // reset data loaded
        //data_loaded = false;

        socket.emit('btn_replay_clear_click', (response) => {
            if (response.error) {
                console.error('Error from server:', response.error)
                alert(response.error)
            } else {
                console.log(response)
            }
            resetPlot()
            index = 0
        })
    })
    
    $('#btnForward').on('click', function () {


        // Send an AJAX request to the Flask route
        socket.emit('btn_replay_forward_click', (response) => {
            if (response.error) {
                console.error('Error from server:', response.error);
                alert(response.error);
            } else {
                console.log(response)
            }
        })
    });
    
    $('#btnBack').on('click', function () {
        // Send an AJAX request to the Flask route
        socket.emit('btn_replay_back_click', (response) => {
            if (response.error) {
                console.error('Error from server:', response.error);
                alert(response.error);
            } else {
                console.log(response)
            }
        })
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
    if (weld_mode==0){
        document.getElementById("textLowPulseVoltage").textContent = "";
        document.getElementById("textHighPulseVoltage").textContent = "";
        document.getElementById("textLowPulseCurrent").textContent = "";
        document.getElementById("textHighPulseCurrent").textContent = "";
        document.getElementById("textLowPulseTime").textContent = "";
        document.getElementById("textHighPulseTime").textContent = "";
        document.getElementById("textAVCTouch").textContent = "";
        document.getElementById("textHeatInput").textContent = "";
        document.getElementById("textArcLength").textContent = "";
        document.getElementById('idPos').textContent = 0;
        document.getElementById('idVel').textContent = 0;
        document.getElementById('idMov').textContent="no";

    }
     // set button label to "Start"
     var button = document.getElementById("btnStartPauseReplay");
     button.textContent = "Start";
     
     // clear dashboard
     dashboardOut.innerHTML = "";

     // clear output Texts Sensor Monitoring
     var id = "textCH";

    for (let i = 0;i<infoContainerArray.length;i++){
        ch_index = infoContainerArray[i].index;
        document.getElementById(id+ch_index).textContent = "";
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
     lamp = document.getElementById("statusLampSPC");
     updateLampColor(lamp,0);
}




// Function to be called when the page loads
window.onload = function() {

    data_loaded = false;

    socket.emit('load_replay_page', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        }
    })

    speedSelect()  // Update speedselect to value present in the option select in case of page reload.

    console.log("onload")

    get_plot_settings().then((axis_data) => {
        console.log("axis Data array: ",axis_data)
        axisDataArray = axis_data

        socket.emit('get_channel_info', (response) => {
            if (response.error) {
                console.error('Error from server:', response.error);
                alert(response.error);
            } else {
                console.log("Replay channel data: ", response)
                console.log("get channel info")
                weld_mode = response.weld_mode


                response.channels.forEach(
                    (channel)=> channelDataArray.push(
                        new ChannelData(
                            channel.channel_index,
                            channel.name,
                            channel.signal_type,
                            channel.range_lower,
                            channel.range_upper,
                            channel.scale,
                            channel.offset,
                            channel.fs,
                            channel.resample_factor,
                            channel.active,
                            channel.axis
                        )
                    )
                );

                channelDataArray.push( // TODO: corresponds to channel 29
                    new SpectrometerData(
                        29,
                        "Spectrometer",
                        5,
                        5,
                        5,
                        1,
                        1
                    )
                )
                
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

                // set switch names
                // setSwitchNames();

                // check switches
                checkSwitches(switchStates);

            }
        })


        fetchAvailableFiles();
        // preparePlot();
        
        // prepare visualization Info
        const visInfoContainer = document.getElementById("visInfo");
        var fpsContainer = createInfoContainer(100,"fpsOutput","fps","col-12");
        visInfoContainer.appendChild(fpsContainer);
    
        
        var avgTimePlotting =  createInfoContainer(101,"avgTimePlotting","Time Elapsed","col-12");
        visInfoContainer.appendChild(avgTimePlotting);
    });
};

window.onunload=function(){

    data_loaded = false;
    socket.emit('leave_replay_page', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log(response)
        }
    })
}



function speedSelect() {
    replay_speed = document.getElementById('speedInput').value;
    console.log("replay speed: ", replay_speed);
    socket.emit('speed_select', replay_speed, (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log(response)
        }
    })
}

function selectFile(page_name){
    console.log("hello from select file");
    
    // reset all containers
    resetAll();

    // reset Plot
    resetPlot();

    // load File
    loadFile(page_name);
}
