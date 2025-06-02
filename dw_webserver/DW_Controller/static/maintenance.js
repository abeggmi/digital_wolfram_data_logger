socket = socket_connect()

socket.on('update_data', function(msg) {
    console.log("Connected in home screen", msg)
})

// Function to be called when the page loads
window.onload = function() {
    socket.emit('load_maintenance_page')
};