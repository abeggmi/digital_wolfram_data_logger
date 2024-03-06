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