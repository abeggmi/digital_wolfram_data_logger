function sensorSelect() {
    var selectedFile = document.getElementById('sensorInput').value;
    
    console.log("Selected Sensor", selectedFile);
    
    $.ajax({
      type: 'POST',
      url: '/sensor_select',
      data: { textfield: selectedFile },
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
        error: function (error) {
            console.error('Error:', error);
        }
    });


};