/**
 * File: create_page_functions.js
 * Description: functions to build the content for a page, used by several pages
 * Author: Mirjam Abegglen abem@zhaw.ch
 * Created: 2024-10-29
 * Last Updated: 2024-11-01
 * Functions: 
 *      - createPositionContainer
 *      - createSection
 *      - createInfoContainer
 *      - createSwitchContainer
 */

//=========================================================================================================
// Shared Variables
//=========================================================================================================


/** createPositionContainer
 * Dynamically creates and populates the position container with left and right columns.
 * Each column contains sections with specific data fields.
 * - Left Column: Contains 'Position' and 'Speed' sections.
 * - Right Column: Contains 'Movement' section.
 */
function createPositionContainer() {
    const container = document.getElementById('positionContainer');
    
    // Left column with two sections
    const leftColumn = document.createElement('div');
    leftColumn.classList.add('left-column');

    const leftSection1 = createSection('Position','[mm]' ,'idPos', "",'left-section');
    const leftSection2 = createSection('Speed', '[mm/min]','idVel', "",'left-section');

    leftColumn.appendChild(leftSection1);
    leftColumn.appendChild(leftSection2);

    // Right column with one section
    const rightColumn = document.createElement('div');
    rightColumn.classList.add('right-column');
    rightColumn.appendChild(createSection('Movement','', 'idMov', 'no', 'right-section'));

    // Append columns to container
    container.appendChild(leftColumn);
    container.appendChild(rightColumn);
}
/**
 * Creates a section element with a label, unit, and value.
 * @param {string} labelText - The text for the label (e.g., 'Position').
 * @param {string} unitText - The text for the unit (e.g., '[mm]'), appended to the label.
 * @param {string} valueId - The unique ID for the value element, used for later updates.
 * @param {string | number} value - The initial value to display in the value element.
 * @param {string} section_type - The class name applied to the section for styling.
 * @returns {HTMLElement} The completed section element with label, unit, and value.
 */
// Helper function to create a section with label and value
function createSection(labelText, unitText, valueId, value,section_type) {
    const section = document.createElement('div');
    section.classList.add(section_type);

    const label = document.createElement('span');
    label.classList.add('label');
    label.textContent = labelText;

    const unit = document.createElement('span');
    unit.classList.add('unit');
    unit.textContent = unitText;

    label.appendChild(unit);


    const valueSpan = document.createElement('span');
    valueSpan.classList.add('value');
    valueSpan.id = valueId;
    valueSpan.textContent = value;

    section.appendChild(label);
    section.appendChild(valueSpan);

    return section;
}

/**
 * Creates an information container with a label and an output field, styled and centered.
 * @param {number} id - Index or identifier for the container, added as a custom attribute.
 * @param {string} idElement - ID for the output element, allowing external reference or updates.
 * @param {string} labelText - Text displayed as the label within the container.
 * @param {string} nrOfCols - Bootstrap column class to define container width (e.g., "col-3").
 * @returns {HTMLElement} The completed container div element with a label and output.
 */
function createInfoContainer(id, idElement,labelText, nrOfCols) {
    // Create container div
    var containerDiv = document.createElement("div");
    containerDiv.classList.add(nrOfCols, "info-container"); // Add Bootstrap col-3 and info-container classes
    containerDiv.index = id;
    // Create center element
    var centerElement = document.createElement("center");
  
    // Create paragraph for label
    var labelParagraph = document.createElement("p");
    labelParagraph.textContent = labelText;
    labelParagraph.style.color = "#474747";
    labelParagraph.style.fontWeight = "bold";
    labelParagraph.style.marginBottom = "1px";
  
    // Create output element
    var outputElement = document.createElement("output");
    outputElement.id = idElement;
    outputElement.setAttribute("type", "text");
    outputElement.style.color = "grey";
    outputElement.style.fontWeight = "bold";
  
    // Append label and output to center element
    centerElement.appendChild(labelParagraph);
    centerElement.appendChild(outputElement);
  
    // Append center element to container div
    containerDiv.appendChild(centerElement);
  
    // Return the container div
    return containerDiv;
  }

/**
 * Creates a switch container with a custom label and color.
 * @param {number} id - Unique identifier for the switch, used for setting element IDs.
 * @param {string} color - Color for the label text.
 * @param {string} labelText - Text displayed as the label for the switch.
 * @returns {HTMLElement} The completed container div element with a styled switch and label.
 */


function createSwitchContainer(id, color,labelText) {
    // Create container div
    var containerDiv = document.createElement("div");
    containerDiv.classList.add("col-6"); // Add Bootstrap col-5 class
    containerDiv.style.margin = "0px"; // Set margin to 0px
    containerDiv.style.padding = "0px"; // Set padding to 0px
    containerDiv.index = id;
    containerDiv.name = labelText;

    // Create switch container div
    var switchContainerDiv = document.createElement("div");
    switchContainerDiv.classList.add("switch-container");
    switchContainerDiv.id = "switchContainer" + id; // Set unique id

    // Create switch label paragraph
    var switchLabel = document.createElement("p");
    switchLabel.textContent = labelText;
    switchLabel.classList.add("switch-label");
    switchLabel.id = "switchLabel" + id; // Set unique id
    switchLabel.style.color = color; // Set label color

    // Create label for switch
    var label = document.createElement("label");
    label.classList.add("switch");

    // Create switch input
    var input = document.createElement("input");
    input.type = "checkbox";
    input.id = "switch" + id; // Set unique id
    input.onclick = switchChanged; // Set onclick event
    input.checked = true; // Checked by default

    // Create slider span
    var sliderSpan = document.createElement("span");
    sliderSpan.classList.add("slider", "round");
    sliderSpan.style.width = "30px"; // Set width of the slider
    sliderSpan.style.height = "17px"; // Set height of the slider

    // Append input and slider to label
    label.appendChild(input);
    label.appendChild(sliderSpan);

    // Append switch label and label to switch container
    switchContainerDiv.appendChild(switchLabel);
    switchContainerDiv.appendChild(label);

    // Append switch container to container div
    containerDiv.appendChild(switchContainerDiv);

    // Return the container div
    return containerDiv;
}