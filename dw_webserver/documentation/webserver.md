[Home](./README.md) > [Structure](./structure.md) > Webserver

# Webserver
The webserver is programmed in Python. It uses [Flask SocketIO](https://flask-socketio.readthedocs.io/en/latest/) to communicate wirelessly with the [client](./client.md). The communication with the measurement devices uses Flask SocketIO to send and receive UDP packets over a seriel connection.
Further, the webserver manages connection information for all connected clients. This consists of a persistent session id, the connection identifier and an associated role. The available roles are 'Observer' and 'Controller'. While both roles allow the client to see all views of the software, only the controller may change the active settings and create new measurements. Additionally, only one session may have the Controller role at once.
The persistent data storage of the webserver is handled through a local database using [SQLAlchemy](https://www.sqlalchemy.org/).

The webserver creates a [DWSessionController](/dw_webserver/DW_Model/dw_session_controller.py) for each active connection.