[Home](./README.md) > [Structure](./structure.md) > Client

# Client
The client uses a Browser-based User Interface to interact with the [Webserver](./webserver.md).
The Client is programmed in JavaScript and uses [SocketIO](https://socket.io/docs/v4/client-api/) to manage the connection with the Webserver. The webpage templates are definbed in HTML, using jinja templating to allow for reusable UI components and reduced code duplication.
Establishing and managing of the connection is handled in [shared_functions.js](/dw_webserver/DW_Controller/static/shared_functions.js). Individual views have their own controller files found in [DW_Controller/static](/dw_webserver/DW_Controller/static/). The HTML templates are found in [DW_Controller/templates](/dw_webserver/DW_Controller/templates/).