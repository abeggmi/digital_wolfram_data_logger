 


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
var fifoBuffer3 = new FifoBuffer(1600);
var fifoBuffer4 = new FifoBuffer(1600);
var fifoBuffer5 = new FifoBuffer(1600);
var fifoBuffer6 = new FifoBuffer(1600);

var ctx = document.getElementById('live-chart').getContext('2d');
var chart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: Array.from({length: 40000},(_,i)=>i),//Array(40000).fill(null).map((_, i) => i),
        datasets: [{
            label: 'Voltage',
            data: fifoBuffer1.toArray(),
            borderColor: 'rgba(186,12,47, 1)',
            borderWidth: 2,
            pointRadius: 0,
            spanGaps: true,
            showLines: false,
            fill: false
        },
        {
            label: 'Current',
            data: fifoBuffer2.toArray(),
            borderColor: 'rgba(0,123,255, 1)',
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
                min : -100,
                max : 100,
            },
            y2:{
                type:'linear',
                min : -100,
                max : 100,
            }
        }
        
    }
});
var ctx2 = document.getElementById('live-chart2').getContext('2d');
var chart2 = new Chart(ctx2, {
    type: 'line',
    data: {
        labels: Array.from({length: 1600},(_,i)=>i),//Array(40000).fill(null).map((_, i) => i),
        datasets: [{
            label: 'Analog1',
            data: fifoBuffer3.toArray(),
            borderColor: 'rgba(186,12,47, 1)',
            borderWidth: 2,
            pointRadius: 0,
            spanGaps: true,
            showLines: false,
            fill: false
        },
        {
            label: 'Analog2',
            data: fifoBuffer4.toArray(),
            borderColor: 'rgba(0,123,255, 1)',
            borderWidth: 2,
            pointRadius: 0,
            spanGaps: true,
            showLines: false,
            fill: false
        },
        {
            label: 'Analog3',
            data: fifoBuffer5.toArray(),
            borderColor: 'rgba(72,61, 139)',
            borderWidth: 2,
            pointRadius: 0,
            spanGaps: true,
            showLines: false,
            fill: false
        },
        {
            label: 'Analog4',
            data: fifoBuffer6.toArray(),
            borderColor: 'rgba(148,0,211, 1)',
            borderWidth: 2,
            pointRadius: 0,
            spanGaps: true,
            showLines: false,
            fill: false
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
                min : -10,
                max : 10,
            }
        }
        
    }
});

socket.on('connect', function() {
    console.log('Connected to server');
});

var lastUpdateTimestamp = performance.now();

socket.on('update_data', function(msg) {
    //console.log('Received data:', msg.data.length);



    if (msg == null || msg.data==0) {
        // If the length is not as expected, do not update the chart
        console.warn('no valid message');
        return;
    }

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

    // Update the FIFO buffer with the incoming data
    fifoBuffer1.push(dataForDataset1)//dataForDataset1);
    fifoBuffer2.push(dataForDataset2);

    // Update the chart with the data from the FIFO buffer
    chart.data.datasets[0].data = fifoBuffer1.toArray();
    chart.data.datasets[1].data = fifoBuffer2.toArray();

    const dataForDataset3 = msg.data.slice(1000, 1020);
    const dataForDataset4 = msg.data.slice(1020,1040);
    const dataForDataset5 = msg.data.slice(1040,1060);
    const dataForDataset6 = msg.data.slice(1060,1080);
 

    // Update the FIFO buffer with the incoming data
    fifoBuffer3.push(dataForDataset3)
    fifoBuffer4.push(dataForDataset4);
    fifoBuffer5.push(dataForDataset5);
    fifoBuffer6.push(dataForDataset6);



    // Update the chart with the data from the FIFO buffer
    chart2.data.datasets[0].data = fifoBuffer3.toArray();
    chart2.data.datasets[1].data = fifoBuffer4.toArray();
    chart2.data.datasets[2].data = fifoBuffer5.toArray();
    chart2.data.datasets[3].data = fifoBuffer6.toArray();



    chart2.update();



    //console.log("fifoBuffer1: ", fifoBuffer1.toArray());

    chart.update();
});

socket.on('update_data2', function(msg) {
    //console.log('Received data:', msg.data.length);



    if (msg == null || msg.data==0) {
        // If the length is not as expected, do not update the chart
        console.warn('no valid message');
        return;
    }

    // Calculate the time elapsed since the last update
    const currentTime = performance.now();
    const timeElapsed = currentTime - lastUpdateTimestamp;

    console.log('Time elapsed:', timeElapsed);
    lastUpdateTimestamp = currentTime;

    // Log the update rate (updates per second)
    //const updateRate = 1000 / timeElapsed; // Convert to updates per second
    //console.log('Update rate:', updateRate.toFixed(2), 'updates per second');

    

    const dataForDataset3 = msg.data.slice(0, 10);
    const dataForDataset4 = msg.data.slice(10,20);
    const dataForDataset5 = msg.data.slice(20,30);
    const dataForDataset6 = msg.data.slice(30,40);
 

    // Update the FIFO buffer with the incoming data
    fifoBuffer3.push(dataForDataset3)
    fifoBuffer4.push(dataForDataset4);
    fifoBuffer5.push(dataForDataset5);
    fifoBuffer6.push(dataForDataset6);



    // Update the chart with the data from the FIFO buffer
    chart2.data.datasets[0].data = fifoBuffer3.toArray();
    chart2.data.datasets[1].data = fifoBuffer4.toArray();
    chart2.data.datasets[2].data = fifoBuffer5.toArray();
    chart2.data.datasets[3].data = fifoBuffer6.toArray();



    chart2.update();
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

    fifoBuffer3.reset();
	fifoBuffer4.reset();
    fifoBuffer5.reset();
    fifoBuffer6.reset();

    chart2.data.datasets[0].data = fifoBuffer3.toArray();
    chart2.data.datasets[1].data = fifoBuffer3.toArray();
    chart2.data.datasets[2].data = fifoBuffer3.toArray();
    chart2.data.datasets[3].data = fifoBuffer3.toArray();

    chart2.update();
	chart.update();
	
    });
});
