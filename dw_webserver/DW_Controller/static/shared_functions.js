/**
 * File: shared_functions.js
 * Description: contains general functions use by several pages
 * Author: Mirjam Abegglen abem@zhaw.ch
 * Created: 2024-10-29
 * Last Updated: 2024-11-01
 * Classes: 

 */

function checkSwitches(switchStates) {
  var idText = "textCH";   // Base ID for text field elements
  var i = 0;               // Loop index, not currently used but defined for potential extension

  // Loop through each element in the switchContainerArray
  for (let i = 0; i < switchContainerArray.length; i++) {

      // Retrieve the index and input element of the current switch
      var ch_index = switchContainerArray[i].index;
      var inputElement = switchContainerArray[i].querySelector("input[type='checkbox']");

      // Check if the switch is on (checked) or off (unchecked)
      if (inputElement.checked) {
          switchStates[ch_index] = 1; // Mark the switch as on in the passed switchStates array
      } else {
          switchStates[ch_index] = 0; // Mark the switch as off
          
          // Clear the plot data for the channel when the switch is off
          plotData[ch_index].y = Array(channelDataArray[ch_index].nr_of_points).fill(null);
          
          // Clear the text content in the associated text field
          var textField = document.getElementById(idText + ch_index);
          textField.textContent = "";
      }
  }
}





// general functions
function updateLampColor(lamp, color){

    if (color==1){
      if (!lamp.classList.contains('lamp-green')){
        lamp.classList.add('lamp-green');
        
      } 
    }else if (color==2){
        if (!lamp.classList.contains('lamp-red')){
            lamp.classList.add('lamp-red');
        }
    } 
    else {
      if (lamp.classList.contains('lamp-green')){
        lamp.classList.remove('lamp-green');
      }
      if (lamp.classList.contains('lamp-red')){
        lamp.classList.remove('lamp-red');
      }
    }
}

function downsample(data, resampling_factor) {
  // Assuming data is an array of numbers
  const downsampledData = [];
  for (let i = 0; i < data.length; i += resampling_factor) {
      let sum = 0;
      for (let j = 0; j < resampling_factor; j++) {
          if (i + j < data.length) {
              sum += data[i + j];
          }
      }
      downsampledData.push(sum / resampling_factor); // Taking average
  }
  return downsampledData;
}

function calculateAverage(array){
  var total = 0;
  var count = 0;

  array.forEach(function(item,index){
      total+=item;
      count++;
  });

  return total/count;
}