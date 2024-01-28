 


class FifoBuffer {
    constructor(size) {
        this.size = size;
        this.buffer = Array(size).fill(1);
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

var nr_of_points = 2*40000;
var fifoBuffer1 = new FifoBuffer(nr_of_points);
var fifoBuffer2 = new FifoBuffer(nr_of_points);

// define plotly graph

// Retrieve the Plotly JSON from the Flask app
var plot_json = {};

// Layout configuration for the Plotly plot
var layout = {
    title: 'Real-time Plotly Update',
    xaxis: { title: 'X-Axis', range: [1, nr_of_points] },
    yaxis: { title: 'Y-Axis', range: [0, 2] }
};

// Generate random line data
var randomLineData = [];
for (let i = 0; i < nr_of_points; i++) {
    randomLineData.push(Math.random());
}

// Initialize the Plotly plot with random line data
// Generate random line data

var data = [{
    x: Array.from({length: nr_of_points}, (_, i) => i), 
    y: randomLineData, 
    type: 'scattergl',
    name: 'Voltage',
},
{
    x: Array.from({length: nr_of_points}, (_, i) => i), 
    y: randomLineData, 
    type: 'scattergl',
    name: 'Current',
}]; 


Plotly.newPlot(plot, data, layout, { responsive: false },{editable: false},{displayModeBar: false},{staticPlot: true});


socket.on('connect', function() {
    console.log('Connected to server');
});

var lastUpdateTimestamp = performance.now();

socket.on('update_data', function(msg) {
    //console.log('Received data:', msg.data);

    
    if (msg == null) {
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

    const dataForDataset1 = msg.data.slice(0, halfLength);
    const dataForDataset2 = msg.data.slice(halfLength);

    // Update the fifoBuffer with the new data
    fifoBuffer1.push(dataForDataset1);
    fifoBuffer2.push(dataForDataset2);

    // Get the data arrays from the fifoBuffer
    const dataArray1 = fifoBuffer1.toArray();
    const dataArray2 = fifoBuffer2.toArray();

    // Update the Plotly plot with the new data

    
    var randomLineData = [];
    for (let i = 0; i < nr_of_points; i++) {
        randomLineData.push(Math.random());
    }
    
    plot.data = [{
        x: Array.from({length: nr_of_points}, (_, i) => i), 
        y: dataArray1, 
        type: 'scattergl'
    },
    {
        x: Array.from({length: nr_of_points}, (_, i) => i), 
        y: dataArray2, 
        type: 'scattergl'
    }]; 
    
    Plotly.redraw(plot);
    console.log(dataArray1.length);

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
    $('#btnClear').on('click', function () {

        // Send an AJAX request to the Flask route
        $.ajax({
            type: 'POST',
            url: '/btn_clear_click',
            error: function (error) {
                console.error('Error:', error);
            }
        });
    });
});
