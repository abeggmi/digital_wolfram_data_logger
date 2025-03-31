/**
 * File: class_definitions.js
 * Description: contains all classed, mostly datastructures to be used by several pages
 * Author: Mirjam Abegglen abem@zhaw.ch
 * Created: 2024-10-29
 * Last Updated: 2024-11-01
 * Classes: 

 */

class ChannelData{
    constructor(index,name, fs, nr_of_values_per_interval,nr_of_points, active,axis){
        this.index = index
        this.name = name
        this.fs = fs;
        this.nr_of_values_per_interval = 0.05*fs;
        if (active==false){
            nr_of_points = 0;
        }
        if (nr_of_points>0){
            console.log("nr of points: " , nr_of_points, "name: ", name)
        }
        
        this.nr_of_points = nr_of_points
        this.fifoBuffer = new FifoBuffer(nr_of_points)
        this.timeVector = []
        this.active = active
        for (let i = 0; i < nr_of_points; i++) {
            const time = i /fs; // time in seconds
            this.timeVector.push(time);
        }
        
        if (axis ==0){
            this.yaxis ='y1';
        }else if (axis ==1){
            this.yaxis ='y2';
        }else if (axis ==2){
            this.yaxis ='y3';
        }else if (axis==3){
            this.yaxis ='y4';
        }

    }
 }

 class SpectrometerData{
    constructor(index,name, fs, nr_of_values_per_interval,nr_of_points, active,axis){
        this.index = index
        this.name = name
        this.spectra = []
        this.wavelengths = this._generate_wavelenghts(195, 1105, 0.2)
        this.fs = fs
        this.nr_of_values_per_interval =0  // TODO: needed to be removed in order to get correct nr_of_receive_values. this.wavelengths.length
        this.nr_of_points = this.wavelengths.length
        this.active = active
        this.axis = axis
    }

    reset() {
        this.spectra = []
    }

    _generate_wavelenghts(start, end, step) {
        let w = []
        let i = 0
        while (start + i * step <= end) {
            w.push(start + i * step)
            i += 1
        }
        return w
    }
 }

 // Definition of FIFO Buffer for Data Storage
class FifoBuffer {
    constructor(size) {
        this.size = size;
        this.buffer = Array(size).fill(null);
    }

    push(data) {
        if (Array.isArray(data)) {
            for (const dataPoint of data) {
                this.buffer.shift();
                this.buffer.push(dataPoint);
            }
        } else {
            this.buffer.shift()
            this.buffer.push(data);
        }
    }

    reset () {
        this.buffer = Array(this.size).fill(null);
    }

    toArray() {
        return Array.from(this.buffer);
    }
}

