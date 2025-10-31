/**
 * File: class_definitions.js
 * Description: contains all classed, mostly datastructures to be used by several pages
 * Author: Mirjam Abegglen abem@zhaw.ch
 * Created: 2024-10-29
 * Last Updated: 2024-11-01
 * Classes: 

 */

class ChannelData{
    constructor(index, name, signal_type, range_lower, range_upper, scale, offset, fs, resample_factor, active,axis){
        this.index = index
        this.name = name
        this.signal_type = signal_type
        this.range_lower = range_lower
        this.range_upper = range_upper
        this.scale = scale
        this.offset = offset
        this.fs = fs
        this.resample_factor = resample_factor
        this.active = active
        this.axis = axis

        if (active) {
            this.nr_of_points = this.fs / this.resample_factor * 4  // points per second * 4 seconds
        } else {
            this.nr_of_points = 0
        }
        this.fifoBuffer = new FifoBuffer(this.nr_of_points)

        this.nr_of_values_per_interval = 0.05 * this.fs / this.resample_factor;

        this.timeVector = []
        this.active = active
        for (let i = 0; i < this.nr_of_points; i++) {
            const time = i / (this.fs / this.resample_factor) // time in seconds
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

