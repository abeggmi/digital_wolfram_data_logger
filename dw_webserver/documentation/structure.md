[Home](./README.md) > Structure

# Structure
The Application is divided in the following main components:

![Structure copmonents](./diagrams/Structure%20Diagram.drawio.png)

- Measurement Computer
    - The measurement computer runs its own logic written in C.
- [Client](./client.md)
    - A browser-based client serves as the user interface for the application. Many can be connected at once.
- [Webserver](./webserver.md)
    - A Webserver written in python serves as a control interface between the measurement computer and the clients. Additionally, the webserver evaluates the measurement data and streams it to connected clients.

This documentation concerns the Client and Server components of the Application.