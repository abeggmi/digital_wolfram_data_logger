// Function to be called when the page loads
socket = socket_connect()

socket.on('connect', function() {
    console.log('Connected to server on session: ', socket.id);
});

socket.on("/file_transfer_progress", function(msg) {
    let success_progress = msg.data.success * 100
    let error_progress = msg.data.error * 100
    let progress_msg = `Download progress: ${(success_progress + error_progress).toFixed(2)}%`

    console.log("File transfer %d % successful, with %d % errors.", success_progress, error_progress)
    $("#file_transfer_progress_bar_sucess").attr('aria-valuenow', success_progress).css('width', success_progress+'%');
    $("#file_transfer_progress_bar_error").attr('aria-valuenow', error_progress).css('width', error_progress+'%');

    $("#file_transfer_progress_label").text(progress_msg);
    if (error_progress > 0){
        $("#file_transfer_info_text").text("Failed to download Files:\n" + msg.data.error_files.join("\n"))
    }
});

window.onload = function() {
    socket.emit('load_file_page'), (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);

        }
    }
    fetchAvailableFiles();
    getAvailableDrives();

};

function fetchAvailableFiles() {
    socket.emit('get_files_file_transfer', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            // Update the options in the file input dropdown
            var fileInput = document.getElementById('select1');
            //fileInput.innerHTML = '<option value="">Select a file from the server</option>';
            response.available_files.forEach(function(file) {
                var option = document.createElement('option');
                option.value = file;
                option.text = file;
                fileInput.add(option);
            })
        }
    })
   
}
function getAvailableDrives(){
    socket.emit('get_drives', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            // Update the options in the file input dropdown
            var fileInput = document.getElementById('usbDrive');
            fileInput.innerHTML = '<option value="">Select Drive</option>';
            response.available_drives.forEach(function(file) {
                var option = document.createElement('option');
                option.value = file;
                option.text = file;
                fileInput.add(option);
            })
        }
    })
}

function selectDrive() {
    var selectedDrive = document.getElementById('usbDrive').value;
  
    console.log("Selected File", selectedDrive);
    socket.emit('select_drive', selectedDrive, (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        } else {
            console.log(response);

            // in the response all available .bin files are listed
            if (response.message){
                    //update options with response.message of destination 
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
        }
    })
}