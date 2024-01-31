 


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

var fifoBuffer1 = new FifoBuffer(40000);
var fifoBuffer2 = new FifoBuffer(40000);

var ctx = document.getElementById('live-chart').getContext('2d');
var chart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: Array(40000).fill(null).map((_, i) => i),
        datasets: [{
            label: 'Voltage',
            data: fifoBuffer1.toArray(),
            borderColor: 'rgba(255,0,0, 1)',
            borderWidth: 2,
            pointRadius: 0,
            spanGaps: true,
            showLines: false,
            fill: false
        },
        {
            label: 'Current',
            data: fifoBuffer2.toArray(),
            borderColor: 'rgba(0,0,255, 1)',
            borderWidth: 2,
            pointRadius: 0,
            spanGaps: true,
            showLines: false,
            fill: false,
            yAxisID: 'y2'
        }
        ]
    },
    options: {
        spanGaps: true,
        animation: false,
        showLines: false,
        scales: {
            x: {
                type: 'linear',
                position: 'bottom',

            },
            y:{
                type:'linear',
                min : -25000,
                max : 25000,
            },
            y2:{
                type:'linear',
                min : -25000,
                max : 25000,
            }
        }
        
    }
});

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

    // Calculate the time elapsed since the last update
    const currentTime = performance.now();
    const timeElapsed = currentTime - lastUpdateTimestamp;

    //console.log('Time elapsed:', timeElapsed);
    lastUpdateTimestamp = currentTime;

    // Log the update rate (updates per second)
    //const updateRate = 1000 / timeElapsed; // Convert to updates per second
    //console.log('Update rate:', updateRate.toFixed(2), 'updates per second');

    const halfLength = msg.data.length / 2;

    const dataForDataset1 = msg.data.slice(0, halfLength);
    const dataForDataset2 = msg.data.slice(halfLength);

    // Update the FIFO buffer with the incoming data
    fifoBuffer1.push(dataForDataset1)//dataForDataset1);
    fifoBuffer2.push(dataForDataset2);

    // Update the chart with the data from the FIFO buffer
    chart.data.datasets[0].data = fifoBuffer1.toArray();
    chart.data.datasets[1].data = fifoBuffer2.toArray();

    console.log("fifoBuffer1: ", fifoBuffer1.toArray());

    chart.update();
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

        fifoBuffer1.reset();
        fifoBuffer2.reset();
        
        chart.data.datasets[0].data = fifoBuffer1.toArray();
        chart.data.datasets[1].data = fifoBuffer2.toArray();


        chart.update();
    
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

        fifoBuffer1.reset();
        fifoBuffer2.reset();
        
        chart.data.datasets[0].data = fifoBuffer1.toArray();
        chart.data.datasets[1].data = fifoBuffer2.toArray();


        chart.update();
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
	
	chart.data.datasets[0].data = fifoBuffer1.toArray();
	chart.data.datasets[1].data = fifoBuffer2.toArray();


	chart.update();
	
    });
});
