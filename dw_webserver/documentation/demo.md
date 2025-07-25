[Home](./README.md) > Demonstration

# Demonstration
For demonstration purposes, the application was set to allow a maximum of 5 concurrent connections This number can be changed in local_config.json > server_connection_pool. The active connections, excluding the contoller session, are shown in the controller's home view. The displayed components are the session id, the view shown at this time and the time in seconds since the connection was established. The final component shown is a button the controller can use to disconnect a client.

### Open questions:
|Question|Answer|
|--------|-----:|
|Should some routes be disabled / hidden for the demo? possibly only for observers, for example hide the request control button||
|Currently, first client to connect becomes Controller, keep this for demo?||
|Should connections requrie a changing access code?||

