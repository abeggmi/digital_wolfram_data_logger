socket = socket_connect()

socket.on('update_data', function(msg) {
    console.log("Connected in home screen", msg)
})

// Function to be called when the page loads
window.onload = function() {
    $.ajax({
        type: 'POST',
        url: '/load_home_page',
        error: function (error) {
            console.error('Error:', error);
        }
    });


};