// Function to be called when the page loads
var socket = io.connect('http://' + document.domain + ':' + location.port + '/test');

socket.on('connect', function() {
    console.log('Connected to server on session: ', socket.id);
});

socket.on("/file_transfer_progress", function(response) {
    let success_progress = response.data.success * 100
    let error_progress = response.data.error * 100
    let progress_msg = `Download progress: ${(success_progress + error_progress).toFixed(2)}%`

    console.log("File transfer %d % successful, with %d % errors.", success_progress, error_progress)
    $("#file_transfer_progress_bar_sucess").attr('aria-valuenow', success_progress).css('width', success_progress+'%');
    $("#file_transfer_progress_bar_error").attr('aria-valuenow', error_progress).css('width', error_progress+'%');

    $("#file_transfer_progress_label").text(progress_msg);
    if (error_progress > 0){
        $("#file_transfer_info_text").text("Failed to download Files:\n" + response.data.error_files.join("\n"))
    }
});

window.onload = function() {

    

    fetchAvailableFiles();
    getAvailableDrives();

    $.ajax({
        type: 'POST',
        url: '/load_file_page',
        error: function (error) {
            console.error('Error:', error);
        }
    });
};

function fetchAvailableFiles() {
    fetch('/get_files_file_transfer')
    .then(function(response) {
        return response.json();
    })
    .then(function(data) {
        // Update the options in the file input dropdown
        var fileInput = document.getElementById('select1');
        //fileInput.innerHTML = '<option value="">Select a file from the server</option>';
        data.available_files.forEach(function(file) {
            var option = document.createElement('option');
            option.value = file;
            option.text = file;
            fileInput.add(option);
        });
    })
    .catch(function(error) {
        console.error('Error fetching available files:', error);
    });
   
}
function getAvailableDrives(){
    fetch('/get_drives')
    .then(function(response) {
        return response.json();
    })
    .then(function(data) {
        // Update the options in the file input dropdown
        var fileInput = document.getElementById('usbDrive');
        fileInput.innerHTML = '<option value="">Select Drive</option>';
        data.available_drives.forEach(function(file) {
            var option = document.createElement('option');
            option.value = file;
            option.text = file;
            fileInput.add(option);
        });
    })
    .catch(function(error) {
        console.error('Error fetching available drives:', error);
    });
}

function selectDrive() {
    var selectedDrive = document.getElementById('usbDrive').value;
  
    console.log("Selected File", selectedDrive);
  
    $.ajax({
      type: 'POST',
      url: '/select_drive',
      data: { textfield: selectedDrive },
      success: function(response) {
          console.log(response);

          // in the response all available .bin files are listed
          if (response.message){
                //update options with data.message of destination 
			var optionData = response.message;
            var destinationSelect = document.getElementById('select2');

			// Clear the destination select
			destinationSelect.innerHTML = "";

			// Add options to the destination select
			for (var i = 0; i < optionData.length; i++) {
				var newOption = new Option(optionData[i],i, "", "");
				destinationSelect.add(newOption);
			}
          }
      },
      error: function(error) {
          console.error('Error:', error);
      }
  });
}