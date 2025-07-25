socket = socket_connect()

socket.on('update_data', function(msg) {
    console.log("Connected in home screen", msg)
})

socket.on('update_connections', function(msg) {
    const client_list = document.getElementById('client-list')
    client_list.innerHTML = ''
    for (const [key, value] of Object.entries(msg)){
        if(value.show){
            var li = document.createElement('li')
            var li_row = document.createElement('div')
            var li_span = document.createElement('span')
            li_span.textContent = key + ": " + value.page + ", " + value.started

            li_button = document.createElement('button')
            li_button.onclick = () => remove_connection(key)
            li_button.textContent = 'X'
            li_button.classList.add('btn')
            li_button.classList.add('btn-light')
            
            li_row.appendChild(li_span)
            li_row.appendChild(li_button)
            li.appendChild(li_row)
            client_list.appendChild(li)
        }
    }
})

function remove_connection(connection_id){
    socket.emit('remove_connection', connection_id)
}

// Function to be called when the page loads
window.onload = function() {
    socket.emit('load_home_page', (response) => {
        if (response.error) {
            console.error('Error from server:', response.error);
            alert(response.error);
        }
    })
};