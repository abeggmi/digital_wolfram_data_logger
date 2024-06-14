// Set the angle value in degrees
let angleInDegrees = 45;

// Convert the angle to radians
let angleInRadians = angleInDegrees * (Math.PI / 180);

// Calculate the x and y coordinates on the circle
let x = Math.cos(angleInRadians);
let y = Math.sin(angleInRadians);

// Define the circle
let circleX = [];
let circleY = [];
for (let i = 0; i < 360; i++) {
    let rad = i * (Math.PI / 180);
    let r = 1+i/1000;
    circleX.push(r*Math.cos(rad));
    circleY.push(r*Math.sin(rad));
}

// Data for the plot
let data = [
    {
        x: circleX,
        y: circleY,
        mode: 'lines',
        name: 'Circle',
        line: {
            color: '#097479',
            width: 3
        }
    },
    {
        x: [x],
        y: [y],
        mode: 'markers',
        name: `Point at ${angleInDegrees}°`,
        marker: {
            size: 10,
            color: 'red'
        }
    }
];

// Layout for the plot
let layout = {
    title: `Point on Circle at ${angleInDegrees}°`,
    xaxis: {
        range: [-1.5, 1.5],
        zeroline: false
    },
    yaxis: {
        range: [-1.5, 1.5],
        scaleanchor: 'x',
        zeroline: false
    },
    shapes: [
        {
            type: 'circle',
            xref: 'x',
            yref: 'y',
            x0: -1,
            y0: -1,
            x1: 1,
            y1: 1,
            line: {
                color: '#097479',
                width: 3
            },
            layer: 'below'
        }
    ],
    width: 600,
    height: 600
};



// Render the plot
Plotly.newPlot('orbital-chart', data, layout);


function weldModeSelect() {
    var selectedMode = document.getElementById('weldMode').value;
    
    console.log("Weld Mode Select", selectedMode);
    
    $.ajax({
      type: 'POST',
      url: '/weld_mode_select',
      data: { textfield: selectedMode },
      success: function(response) {
          console.log(response);
      },
      error: function(error) {
          console.error('Error:', error);
      }
    });
}



// Function to be called when the page loads
window.onload = function() {


    $.ajax({
        type: 'POST',
        url: '/load_settings_page',
        success: function(response) {
            
            // write weld mode
            if (response.message == '0'){
                console.log("normal mode");
            }else if (response.message =='1'){
                console.log("orbital mode");
            }
            document.getElementById("weldMode").selectedIndex =response.message;
            
        },
        error: function (error) {
            console.error('Error:', error);
        }
    });



   



};




