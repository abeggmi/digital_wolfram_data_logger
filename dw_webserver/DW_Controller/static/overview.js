// global variables
var channelDataArray=[]
var axisDataArray = [];
var plotData=[];
var nr_of_analog_channels = 29;
var switchStates = Array.from({length:nr_of_analog_channels}).fill(0);
var colormap = ['#5f4690', '#38a6a5', '#1d6996', '#e17c05', '#0f8554', '#73af48', '#edad08','#cc503e', '#94346e', '#6f4070', '#666666','#88ccee', '#cc6677', '#ddcc77', '#117733', '#332288', '#aa4499', '#44aa99', '#999933', '#882255', '#661100', '#888888','#e58606', '#5d69b1', '#52bca3', '#99c945', '#cc61b0', '#24796c', '#daa51b', '#2f8ac4', '#764e9f', '#ed645a', '#a5aa99']
var switchContainerArray = []
var weld_mode = 0                   // 0: normal, 1: orbital
var shadedRegions;
var nr_of_receive_values;
var page_name = "overview";
var x_axis_range = 4;
var layout;

// Define Time Vectors for 10 kHz Signal
var resample_factor = 1;
const fs = 10000; // 10kHz rate that is sent by the server
const samplingRate1 = fs/resample_factor; // 10 kHz
const duration = 1*60; // seconds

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


// Definition of Websocket
socket = socket_connect()

// Function to be called when the page loads
window.onload = function() {

    data_loaded = false;
    socket.emit('load_overview_page', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        }
    })

    get_plot_settings().then((axis_data) => {
        axisDataArray = axis_data
        console.log("axis Data array: ",axisDataArray)

        socket.emit('get_channel_info', (response) => {
            if (response.error) {
                console.error('Error from server:', response.error);
                alert(response.error);
            } else {
                weld_mode = response.weld_mode
                
                // // for each active channel create a channel data object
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

                // prepare data container
                channelDataArray.forEach((channel)=> plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis}))

                // for oxygen channel CH28 set nr_of_receive values per interval to one (HARDCODED)
                channelDataArray[28].nr_of_values_per_interval=1;

                // prepare plot according to channel data
                preparePlot();

                channelDataArray.forEach((channel)=> nr_of_receive_values+=channel.nr_of_values_per_interval);
                
                console.log(channelDataArray)
                console.log(switchContainerArray)
                // check switches
                checkSwitches(switchStates);

            }
        })
    
        fetchAvailableFiles();
        
    })
    
};

function preparePlot(){
    // prepare data container
    channelDataArray.forEach((channel)=> plotData.push({x:channel.timeVector,y:channel.fifoBuffer.toArray(),type:'scattergl',name:channel.name,yaxis:channel.yaxis}))

    var counter = 0;
    for (let i = 0;i<nr_of_analog_channels;i++){

        if (channelDataArray[i].active==1){
            switchContainerArray.push(createSwitchContainer(i, colormap[i],channelDataArray[i].name));
            counter+=1;
            // Append the switch container  and infocontainer to corresponding to a parent element
            document.getElementById("plotSettings").appendChild(switchContainerArray[switchContainerArray.length-1]);
            
        }
    }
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

    // generate Plot
    Plotly.newPlot("overview-chart", plotData, layout, {staticPlot:false});
}

function switchChanged() {

    // Loop through each element in the switchContainerArray
    for (let i = 0; i < switchContainerArray.length; i++) {

        // Retrieve the index and input element of the current switch
        var ch_index = switchContainerArray[i].index;
        var inputElement = switchContainerArray[i].querySelector("input[type='checkbox']");

        // Check if the switch is on (checked) or off (unchecked)
        if (inputElement.checked) {
            switchStates[ch_index] = 1; // Mark the switch as on in the passed switchStates array
            Plotly.update('overview-chart', {
                line: [{color: 'green', width: 5}], // Change line color and width
                marker: [null] // No markers
            }, {}, [0]); // Update first trace
            console.log("switch off")

        } else {
            switchStates[ch_index] = 0; // Mark the switch as off
            Plotly.update('overview-chart', {
                line: [{color: 'blue', width: 2}], // Reset line color and width
                marker: [null] // No markers
            }, {}, [0]); // Update first trace
            console.log("switch on")
        
        }
    }

   
}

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

socket.on('update_dashboard',function(msg){

    // Dashboard string

    const newLine = document.createElement('div');
    newLine.textContent = msg.data;
    newLine.style.backgroundColor = msg.color;
    newLine.style.fontSize = "16px";


    dashboardOut.appendChild(newLine);
    dashboardOut.scrollTop = dashboardOut.scrollHeight;
   
});

socket.on('send_ch_overview', function(msg) {

    var channel_index = msg.channel;
    var data = msg.data;
    console.log(channelDataArray)
    console.log("channel index: ", channel_index)
    var channel = channelDataArray[channel_index];
    

    const timeInterval = 0.0025;
    const time = Array.from({ length: data.length }, (_, index) => (index * timeInterval));
    console.log("time: ", time)
    // plotData.push({x:time,y:data,type:'scattergl',name:channel.name,yaxis:'y1'})
    plotData[channel_index].y = data;
    plotData[channel_index].x = time;

    x_axis_range = time[time.length-1];
    layout.xaxis.range = [0, x_axis_range];

    Plotly.react("overview-chart", plotData, layout, {staticPlot:false});



});
