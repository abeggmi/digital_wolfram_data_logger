 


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
const nr_of_points = 40000;
var fifoBuffer1 = new FifoBuffer(40000);
var fifoBuffer2 = new FifoBuffer(40000);
var fifoBuffer3 = new FifoBuffer(1600);
var fifoBuffer4 = new FifoBuffer(1600);
var fifoBuffer5 = new FifoBuffer(1600);
var fifoBuffer6 = new FifoBuffer(1600);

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
    title: 'Live Data',
    xaxis: { title: 'time [s]', range: [0, 4] },
    yaxis: { title: '', range: [-100, 100] },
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
},
{
    x: timeVector, 
    y: fifoBuffer2.toArray(), 
    type: 'scattergl',
    name: 'Current',
},
{
    x: timeVector2, 
    y: fifoBuffer3.toArray(), 
    type: 'scattergl',
    name: 'An1',
},
{
    x: timeVector2, 
    y: fifoBuffer4.toArray(), 
    type: 'scattergl',
    name: 'An2',
},
{
    x: timeVector2, 
    y: fifoBuffer5.toArray(), 
    type: 'scattergl',
    name: 'An3',
},
{
    x: timeVector2, 
    y: fifoBuffer6.toArray(), 
    type: 'scattergl',
    name: 'An4',
}

]; 

Plotly.newPlot("live-chart", data, layout, {staticPlot:true});




socket.on('connect', function() {
    console.log('Connected to server');
});

var lastUpdateTimestamp = performance.now();

socket.on('update_data', function(msg) {
    var plot = document.getElementById('live-chart');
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
        name: 'Voltage'
    },
    {
        x: timeVector, 
        y: dataArray2, 
        type: 'scattergl',
        name: 'Current'
    },
    {
        x: timeVector2, 
        y: dataArray3, 
        type: 'scattergl',
        name: 'An1'
    },
    {
        x: timeVector2, 
        y: dataArray4, 
        type: 'scattergl',
        name: 'An2'
    },
    {
        x: timeVector2, 
        y: dataArray5, 
        type: 'scattergl',
        name: 'An3'
    },
    {
        x: timeVector2, 
        y: dataArray6, 
        type: 'scattergl',
        name: 'An4'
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
        name: 'Voltage'
    },
    {
        x: timeVector, 
        y: dataArray2, 
        type: 'scattergl',
        name: 'Current'
    },
    {
        x: timeVector2, 
        y: dataArray3, 
        type: 'scattergl',
        name: 'An1'
    },
    {
        x: timeVector2, 
        y: dataArray4, 
        type: 'scattergl',
        name: 'An2'
    },
    {
        x: timeVector2, 
        y: dataArray5, 
        type: 'scattergl',
        name: 'An3'
    },
    {
        x: timeVector2, 
        y: dataArray6, 
        type: 'scattergl',
        name: 'An4'
    }
    ]; 
    
    Plotly.react(plot,data,layout, {staticPlot:true});
}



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

        resetPlot();
    
    });
});

    // JavaScript code to handle button click
    $(document).ready(function () {
    $('#btnStop').on('click', function () {

        running = 0;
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
	// Update the chart with the data from the FIFO buffer
	fifoBuffer1.reset();
	fifoBuffer2.reset();
    fifoBuffer3.reset();
	fifoBuffer4.reset();
    fifoBuffer5.reset();
    fifoBuffer6.reset();



	
    });
});
