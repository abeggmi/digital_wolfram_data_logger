socket = socket_connect()

socket.on('update_data', function(msg) {
    console.log("Connected in home screen", msg)
})

socket.on('update_connections', function(msg) {
    const client_list = document.getElementById('client-list')
    client_list.innerHTML = ''

    var h3 = document.createElement('h3')
    h3.textContent = 'Clients'
    client_list.appendChild(h3)
    
    var ul = document.createElement('ul')
    client_list.appendChild(ul)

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
            ul.appendChild(li)
        }
    }
})

function reconnect_connection(){
    socket.emit('connect_hardware_socket', (response) => {
        if (response.error) {
            alert(response.error)
        } else {
            console.log(response.message)
        }
    })
}

function disconnect_connection(){
    socket.emit('disconnect_hardware_socket', (response) => {
        if (response.error) {
            alert(response.error)
        } else {
            console.log(response)
        }
    })
}

function reset__connection(){
    socket.emit('reset_hardware_socket', (response) => {
        if (response.error) {
            alert(response.error)
        } else {
            console.log(response)
        }
    })
}

function get_connection_status(){
    socket.emit('get_connection_status', (response) => {
        console.log(response)
        if (response.error) {
            alert(response.error)
        } else {
            update_connection_status(response.status)
        }
    })

}

function update_connection_status(connection_status){
    if (typeof(connection_status) == 'string'){
        state_text = document.getElementById('connection-status')
        state_text.textContent = connection_status
        
        document.getElementById('btn-reconnect').style.display='none'
        document.getElementById('btn-disconnect').style.display='none'
        document.getElementById('btn-reset').style.display='none'
        switch(connection_status){
            case 'idle':
                document.getElementById('btn-reconnect').style.display='block'
                break

            case 'connected':
                document.getElementById('btn-disconnect').style.display='block'
                break
            
            case 'error':
                document.getElementById('btn-reset').style.display='block'
                break

            default:
                console.log("No button enabled for state: ", connection_status)
        }
    }
}

socket.on('update_connection_status', function(msg) {
    update_connection_status(msg.message)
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
        } else {
            get_connection_status()
        }
    })
};