socket = socket_connect()

socket.on('update_data', function(msg) {
    console.log("Connected in home screen", msg)
})

// Function to be called when the page loads
window.onload = function() {
    socket.emit('load_maintenance_page', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        }
    })
};