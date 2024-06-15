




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




